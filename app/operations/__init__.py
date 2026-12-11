# app/operations.py

"""
Module: operations.py

This module contains basic arithmetic functions that perform addition, subtraction,
multiplication, and division of two numbers. These functions are foundational for
building more complex applications, such as calculators or financial tools.

Functions:
- add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the sum of a and b.
- subtract(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the difference when b is subtracted from a.
- multiply(a: Union[int, float], b: Union[int, float]) -> Union[int, float]: Returns the product of a and b.
- divide(a: Union[int, float], b: Union[int, float]) -> float: Returns the quotient when a is divided by b. Raises ValueError if b is zero.

Usage:
These functions can be imported and used in other modules or integrated into APIs
to perform arithmetic operations based on user input.
"""

from typing import Union  # Import Union for type hinting multiple possible types
import math 
# Define a type alias for numbers that can be either int or float
Number = Union[int, float]

def add(a: Number, b: Number) -> Number:
    """
    Add two numbers and return the result.

    Parameters:
    - a (int or float): The first number to add.
    - b (int or float): The second number to add.

    Returns:
    - int or float: The sum of a and b.

    Example:
    >>> add(2, 3)
    5
    >>> add(2.5, 3)
    5.5
    """
    # Perform addition of a and b
    result = a + b
    return result

def subtract(a: Number, b: Number) -> Number:
    """
    Subtract the second number from the first and return the result.

    Parameters:
    - a (int or float): The number from which to subtract.
    - b (int or float): The number to subtract.

    Returns:
    - int or float: The difference between a and b.

    Example:
    >>> subtract(5, 3)
    2
    >>> subtract(5.5, 2)
    3.5
    """
    # Perform subtraction of b from a
    result = a - b
    return result

def multiply(a: Number, b: Number) -> Number:
    """
    Multiply two numbers and return the product.

    Parameters:
    - a (int or float): The first number to multiply.
    - b (int or float): The second number to multiply.

    Returns:
    - int or float: The product of a and b.

    Example:
    >>> multiply(2, 3)
    6
    >>> multiply(2.5, 4)
    10.0
    """
    # Perform multiplication of a and b
    result = a * b
    return result

def divide(a: Number, b: Number) -> float:
    """
    Divide the first number by the second and return the quotient.

    Parameters:
    - a (int or float): The dividend.
    - b (int or float): The divisor.

    Returns:
    - float: The quotient of a divided by b.

    Raises:
    - ValueError: If b is zero, as division by zero is undefined.

    Example:
    >>> divide(6, 3)
    2.0
    >>> divide(5.5, 2)
    2.75
    >>> divide(5, 0)
    Traceback (most recent call last):
        ...
    ValueError: Cannot divide by zero!
    """
    # Check if the divisor is zero to prevent division by zero
    if b == 0:
        # Raise a ValueError with a descriptive message
        raise ValueError("Cannot divide by zero!")
    
    # Perform division of a by b and return the result as a float
    result = a / b
    return result

import math  # Used to detect results that are not finite numbers

def modulus(a: Number, b: Number) -> Number:
    """
    Return the remainder when the first number is divided by the second.

    The result takes the sign of the divisor (Python semantics), so
    modulus(-7, 3) is 2, not -1.

    Parameters:
    - a (int or float): The dividend.
    - b (int or float): The divisor.

    Returns:
    - int or float: The remainder of a divided by b.

    Raises:
    - ValueError: If b is zero, as modulus by zero is undefined.

    Example:
    >>> modulus(10, 3)
    1
    >>> modulus(-7, 3)
    2
    >>> modulus(7.5, 2)
    1.5
    >>> modulus(5, 0)
    Traceback (most recent call last):
        ...
    ValueError: Cannot take modulus by zero!
    """
    # Check if the divisor is zero to prevent modulus by zero
    if b == 0:
        raise ValueError("Cannot take modulus by zero!")

    # Perform the modulus operation and return the remainder
    result = a % b
    return result

def exponentiation(a: Number, b: Number) -> float:
    """
    Raise the first number to the power of the second and return the result.

    Parameters:
    - a (int or float): The base.
    - b (int or float): The exponent.

    Returns:
    - float: a raised to the power b.

    Raises:
    - ValueError: If the result is not a real, finite number:
        * zero raised to a negative power (division by zero)
        * a negative base with a fractional exponent (a complex number)
        * a result too large to represent

    Example:
    >>> exponentiation(2, 3)
    8.0
    >>> exponentiation(9, 0.5)
    3.0
    >>> exponentiation(2, -1)
    0.5
    >>> exponentiation(-8, 0.5)
    Traceback (most recent call last):
        ...
    ValueError: A negative base needs a whole-number exponent!
    """
    base = float(a)
    exponent = float(b)

    # Zero to a negative power would divide by zero
    if base == 0 and exponent < 0:
        raise ValueError("Zero cannot be raised to a negative power!")

    # Python returns a complex number here, which cannot be stored as a float
    if base < 0 and not exponent.is_integer():
        raise ValueError("A negative base needs a whole-number exponent!")

    try:
        result = base ** exponent
    except OverflowError:
        raise ValueError("The result is too large to calculate!")

    # Guard against infinity or NaN slipping through
    if not math.isfinite(result):
        raise ValueError("The result is too large to calculate!")

    return result