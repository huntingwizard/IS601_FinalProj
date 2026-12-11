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


