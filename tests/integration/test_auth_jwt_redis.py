import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi import HTTPException
from jose import jwt as jose_jwt

import app.auth.jwt as jwt_module
import app.auth.redis as redis_module
from app.auth.jwt import create_token, decode_token, get_current_user
from app.core.config import settings
from app.schemas.token import TokenType


import concurrent.futures

_original_run = asyncio.run


def _run_in_thread(coro, **kwargs):
    # Playwright's sync API keeps a loop running in the main thread,
    # so run each coroutine on its own loop in a worker thread.
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(_original_run, coro, **kwargs).result()


asyncio.run = _run_in_thread

@pytest.fixture
def not_blacklisted():
    with patch("app.auth.jwt.is_blacklisted", new=AsyncMock(return_value=False)) as mock:
        yield mock


# ---- create_token -----------------------------------------------------------
def test_create_token_accepts_uuid_and_custom_expiry():
    uid = uuid4()
    token = create_token(uid, TokenType.ACCESS, expires_delta=timedelta(minutes=5))
    payload = jose_jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == str(uid)


def test_create_token_wraps_encode_failures():
    with patch.object(jwt_module.jwt, "encode", side_effect=RuntimeError("boom")):
        with pytest.raises(HTTPException) as exc:
            create_token(uuid4(), TokenType.ACCESS)
    assert exc.value.status_code == 500


# ---- decode_token -----------------------------------------------------------
@pytest.mark.parametrize("token_type", [TokenType.ACCESS, TokenType.REFRESH])
def test_decode_token_valid(not_blacklisted, token_type):
    uid = uuid4()
    payload = asyncio.run(decode_token(create_token(uid, token_type), token_type))
    assert payload["sub"] == str(uid) and payload["type"] == token_type.value


def test_decode_token_expired(not_blacklisted):
    token = create_token(uuid4(), TokenType.ACCESS, expires_delta=timedelta(seconds=-30))
    with pytest.raises(HTTPException) as exc:
        asyncio.run(decode_token(token, TokenType.ACCESS))
    assert exc.value.detail == "Token has expired"
    # The same token decodes when expiry checking is turned off.
    assert asyncio.run(decode_token(token, TokenType.ACCESS, verify_exp=False))["sub"]


def test_decode_token_wrong_type(not_blacklisted):
    token = jose_jwt.encode(
        {"sub": str(uuid4()), "type": "refresh", "jti": "abc",
         "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
        settings.JWT_SECRET_KEY, algorithm=settings.ALGORITHM,
    )
    with pytest.raises(HTTPException) as exc:
        asyncio.run(decode_token(token, TokenType.ACCESS))
    assert exc.value.detail == "Invalid token type"


def test_decode_token_revoked():
    token = create_token(uuid4(), TokenType.ACCESS)
    with patch("app.auth.jwt.is_blacklisted", new=AsyncMock(return_value=True)):
        with pytest.raises(HTTPException) as exc:
            asyncio.run(decode_token(token, TokenType.ACCESS))
    assert exc.value.detail == "Token has been revoked"


def test_decode_token_garbage(not_blacklisted):
    with pytest.raises(HTTPException) as exc:
        asyncio.run(decode_token("not.a.token", TokenType.ACCESS))
    assert exc.value.detail == "Could not validate credentials"


# ---- get_current_user (the database-backed version in jwt.py) ----------------
def db_returning(user):
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    return db


def test_get_current_user_returns_active_user(not_blacklisted):
    user = MagicMock(is_active=True)
    token = create_token(uuid4(), TokenType.ACCESS)
    assert asyncio.run(get_current_user(token, db_returning(user))) is user


def test_get_current_user_unknown_user(not_blacklisted):
    token = create_token(uuid4(), TokenType.ACCESS)
    with pytest.raises(HTTPException) as exc:
        asyncio.run(get_current_user(token, db_returning(None)))
    assert exc.value.status_code == 401 and "User not found" in exc.value.detail


def test_get_current_user_inactive_user(not_blacklisted):
    token = create_token(uuid4(), TokenType.ACCESS)
    with pytest.raises(HTTPException) as exc:
        asyncio.run(get_current_user(token, db_returning(MagicMock(is_active=False))))
    assert exc.value.status_code == 401 and "Inactive user" in exc.value.detail


def test_get_current_user_bad_token(not_blacklisted):
    with pytest.raises(HTTPException) as exc:
        asyncio.run(get_current_user("garbage", db_returning(None)))
    assert exc.value.status_code == 401


# ---- redis helpers ----------------------------------------------------------
def test_redis_helpers(monkeypatch):
    fake = AsyncMock()
    fake.exists.return_value = 1
    monkeypatch.setattr(redis_module.aioredis, "from_url", lambda url: fake)
    if hasattr(redis_module.get_redis, "redis"):
        del redis_module.get_redis.redis

    async def scenario():
        assert await redis_module.get_redis() is fake
        assert await redis_module.get_redis() is fake          # cached on second call
        await redis_module.add_to_blacklist("abc", 60)
        fake.set.assert_awaited_once_with("blacklist:abc", "1", ex=60)
        assert await redis_module.is_blacklisted("abc") == 1

    try:
        asyncio.run(scenario())
    finally:
        if hasattr(redis_module.get_redis, "redis"):
            del redis_module.get_redis.redis