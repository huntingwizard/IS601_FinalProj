import pytest
import uuid

from app.models.calculation import (
    Calculation,
    Addition,
    Subtraction,
    Multiplication,
    Division,
    Modulus,
    Exponentiation,
)

# Helper function to create a dummy user_id for testing.
def dummy_user_id():
    return uuid.uuid4()

def test_addition_get_result():
    """
    Test that Addition.get_result returns the correct sum.
    """
    inputs = [10, 5, 3.5]
    addition = Addition(user_id=dummy_user_id(), inputs=inputs)
    result = addition.get_result()
    assert result == sum(inputs), f"Expected {sum(inputs)}, got {result}"

def test_subtraction_get_result():
    """
    Test that Subtraction.get_result returns the correct difference.
    """
    inputs = [20, 5, 3]
    subtraction = Subtraction(user_id=dummy_user_id(), inputs=inputs)
    # Expected: 20 - 5 - 3 = 12
    result = subtraction.get_result()
    assert result == 12, f"Expected 12, got {result}"

def test_multiplication_get_result():
    """
    Test that Multiplication.get_result returns the correct product.
    """
    inputs = [2, 3, 4]
    multiplication = Multiplication(user_id=dummy_user_id(), inputs=inputs)
    result = multiplication.get_result()
    assert result == 24, f"Expected 24, got {result}"

def test_division_get_result():
    """
    Test that Division.get_result returns the correct quotient.
    """
    inputs = [100, 2, 5]
    division = Division(user_id=dummy_user_id(), inputs=inputs)
    # Expected: 100 / 2 / 5 = 10
    result = division.get_result()
    assert result == 10, f"Expected 10, got {result}"

def test_division_by_zero():
    """
    Test that Division.get_result raises ValueError when dividing by zero.
    """
    inputs = [50, 0, 5]
    division = Division(user_id=dummy_user_id(), inputs=inputs)
    with pytest.raises(ValueError, match="Cannot divide by zero."):
        division.get_result()

def test_calculation_factory_addition():
    """
    Test the Calculation.create factory method for addition.
    """
    inputs = [1, 2, 3]
    calc = Calculation.create(
        calculation_type='addition',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Check that the returned instance is an Addition.
    assert isinstance(calc, Addition), "Factory did not return an Addition instance."
    assert calc.get_result() == sum(inputs), "Incorrect addition result."

def test_calculation_factory_subtraction():
    """
    Test the Calculation.create factory method for subtraction.
    """
    inputs = [10, 4]
    calc = Calculation.create(
        calculation_type='subtraction',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 10 - 4 = 6
    assert isinstance(calc, Subtraction), "Factory did not return a Subtraction instance."
    assert calc.get_result() == 6, "Incorrect subtraction result."

def test_calculation_factory_multiplication():
    """
    Test the Calculation.create factory method for multiplication.
    """
    inputs = [3, 4, 2]
    calc = Calculation.create(
        calculation_type='multiplication',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 3 * 4 * 2 = 24
    assert isinstance(calc, Multiplication), "Factory did not return a Multiplication instance."
    assert calc.get_result() == 24, "Incorrect multiplication result."

def test_calculation_factory_division():
    """
    Test the Calculation.create factory method for division.
    """
    inputs = [100, 2, 5]
    calc = Calculation.create(
        calculation_type='division',
        user_id=dummy_user_id(),
        inputs=inputs,
    )
    # Expected: 100 / 2 / 5 = 10
    assert isinstance(calc, Division), "Factory did not return a Division instance."
    assert calc.get_result() == 10, "Incorrect division result."

def test_calculation_factory_invalid_type():
    """
    Test that Calculation.create raises a ValueError for an unsupported calculation type.
    """
    with pytest.raises(ValueError, match="Unsupported calculation type"):
        Calculation.create(
            calculation_type='ivnalid',  # unsupported type
            user_id=dummy_user_id(),
            inputs=[10, 3],
        )

def test_invalid_inputs_for_addition():
    """
    Test that providing non-list inputs to Addition.get_result raises a ValueError.
    """
    addition = Addition(user_id=dummy_user_id(), inputs="not-a-list")
    with pytest.raises(ValueError, match="Inputs must be a list of numbers."):
        addition.get_result()

def test_invalid_inputs_for_subtraction():
    """
    Test that providing fewer than two numbers to Subtraction.get_result raises a ValueError.
    """
    subtraction = Subtraction(user_id=dummy_user_id(), inputs=[10])
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        subtraction.get_result()

def test_invalid_inputs_for_division():
    """
    Test that providing fewer than two numbers to Division.get_result raises a ValueError.
    """
    division = Division(user_id=dummy_user_id(), inputs=[10])
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        division.get_result()

def test_modulus_get_result():
    """
    Test that Modulus.get_result returns the remainder, applied left to right.
    """
    # Expected: (20 % 7) % 4 = 6 % 4 = 2
    modulus = Modulus(user_id=dummy_user_id(), inputs=[20, 7, 4])
    assert modulus.get_result() == 2, "Incorrect modulus result."

def test_modulus_sign_follows_divisor():
    """
    Test that a negative dividend gives a result with the sign of the divisor.
    """
    modulus = Modulus(user_id=dummy_user_id(), inputs=[-7, 3])
    assert modulus.get_result() == 2, "Expected 2, got a different sign."

def test_modulus_by_zero():
    """
    Test that Modulus.get_result raises ValueError when the divisor is zero.
    """
    modulus = Modulus(user_id=dummy_user_id(), inputs=[10, 0])
    with pytest.raises(ValueError, match="modulus by zero"):
        modulus.get_result()

def test_invalid_inputs_for_modulus():
    """
    Test that fewer than two numbers, or non-list inputs, raise a ValueError.
    """
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        Modulus(user_id=dummy_user_id(), inputs=[10]).get_result()
    with pytest.raises(ValueError, match="Inputs must be a list of numbers."):
        Modulus(user_id=dummy_user_id(), inputs="not-a-list").get_result()

def test_exponentiation_get_result():
    """
    Test that Exponentiation.get_result raises the first number to each power in turn.
    """
    # Expected: (2 ** 3) ** 2 = 64
    exponentiation = Exponentiation(user_id=dummy_user_id(), inputs=[2, 3, 2])
    assert exponentiation.get_result() == 64, "Incorrect exponentiation result."

def test_exponentiation_fractional_and_negative_exponents():
    """
    Test fractional exponents (roots) and negative exponents.
    """
    assert Exponentiation(user_id=dummy_user_id(), inputs=[9, 0.5]).get_result() == 3
    assert Exponentiation(user_id=dummy_user_id(), inputs=[2, -1]).get_result() == 0.5
    assert Exponentiation(user_id=dummy_user_id(), inputs=[-2, 3]).get_result() == -8

def test_exponentiation_negative_base_fractional_exponent():
    """
    Test that a negative base with a fractional exponent is rejected,
    because Python would return a complex number.
    """
    exponentiation = Exponentiation(user_id=dummy_user_id(), inputs=[-8, 0.5])
    with pytest.raises(ValueError, match="whole-number exponent"):
        exponentiation.get_result()

def test_exponentiation_zero_to_negative_power():
    """
    Test that zero raised to a negative power is rejected (division by zero).
    """
    exponentiation = Exponentiation(user_id=dummy_user_id(), inputs=[0, -1])
    with pytest.raises(ValueError, match="negative power"):
        exponentiation.get_result()

def test_exponentiation_overflow():
    """
    Test that a result too large to represent is rejected instead of returning infinity.
    """
    exponentiation = Exponentiation(user_id=dummy_user_id(), inputs=[10, 400])
    with pytest.raises(ValueError, match="too large"):
        exponentiation.get_result()

def test_invalid_inputs_for_exponentiation():
    """
    Test that fewer than two numbers raises a ValueError.
    """
    exponentiation = Exponentiation(user_id=dummy_user_id(), inputs=[2])
    with pytest.raises(ValueError, match="Inputs must be a list with at least two numbers."):
        exponentiation.get_result()

def test_calculation_factory_modulus():
    """
    Test the Calculation.create factory method for modulus.
    """
    calc = Calculation.create(
        calculation_type='modulus',
        user_id=dummy_user_id(),
        inputs=[10, 3],
    )
    assert isinstance(calc, Modulus), "Factory did not return a Modulus instance."
    assert calc.get_result() == 1, "Incorrect modulus result."

def test_calculation_factory_exponentiation():
    """
    Test the Calculation.create factory method for exponentiation, including case-insensitivity.
    """
    calc = Calculation.create(
        calculation_type='EXPONENTIATION',
        user_id=dummy_user_id(),
        inputs=[2, 3],
    )
    assert isinstance(calc, Exponentiation), "Factory did not return an Exponentiation instance."
    assert calc.get_result() == 8, "Incorrect exponentiation result."

ALL_MODELS = [Addition, Subtraction, Multiplication, Division, Modulus, Exponentiation]


@pytest.mark.parametrize("model", ALL_MODELS)
def test_every_model_rejects_non_list_inputs(model):
    with pytest.raises(ValueError, match="Inputs must be a list of numbers."):
        model(user_id=dummy_user_id(), inputs="not-a-list").get_result()


@pytest.mark.parametrize("model", ALL_MODELS)
def test_every_model_requires_two_inputs(model):
    with pytest.raises(ValueError, match="at least two numbers"):
        model(user_id=dummy_user_id(), inputs=[1]).get_result()


def test_base_calculation_get_result_is_abstract():
    with pytest.raises(NotImplementedError):
        Calculation(user_id=dummy_user_id(), inputs=[1, 2]).get_result()


def test_calculation_repr():
    calc = Addition(user_id=dummy_user_id(), inputs=[1, 2])
    assert "inputs=[1, 2]" in repr(calc)


def test_exponentiation_infinite_result_is_rejected():
    calc = Exponentiation(user_id=dummy_user_id(), inputs=[float("inf"), 2])
    with pytest.raises(ValueError, match="too large"):
        calc.get_result()