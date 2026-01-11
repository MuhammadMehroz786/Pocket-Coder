#!/usr/bin/env python3
"""
Fibonacci number calculator with multiple implementation approaches.
"""


def fibonacci_recursive(n):
    """
    Calculate the nth Fibonacci number using recursion.

    Args:
        n: The position in the Fibonacci sequence (0-indexed)

    Returns:
        The nth Fibonacci number

    Note: This is inefficient for large n due to repeated calculations.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n
    return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)


def fibonacci_iterative(n):
    """
    Calculate the nth Fibonacci number using iteration.

    Args:
        n: The position in the Fibonacci sequence (0-indexed)

    Returns:
        The nth Fibonacci number

    Note: This is efficient and recommended for most use cases.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n

    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fibonacci_sequence(count):
    """
    Generate a list of the first 'count' Fibonacci numbers.

    Args:
        count: How many Fibonacci numbers to generate

    Returns:
        A list of Fibonacci numbers
    """
    if count < 0:
        raise ValueError("count must be non-negative")
    if count == 0:
        return []
    if count == 1:
        return [0]

    sequence = [0, 1]
    for i in range(2, count):
        sequence.append(sequence[i - 1] + sequence[i - 2])
    return sequence


def main():
    """Demonstrate the Fibonacci functions."""
    print("Fibonacci Number Calculator\n")

    # Example 1: Calculate specific Fibonacci numbers
    print("Individual Fibonacci numbers:")
    for n in [5, 10, 15, 20]:
        result = fibonacci_iterative(n)
        print(f"  F({n}) = {result}")

    print("\nFirst 15 Fibonacci numbers:")
    sequence = fibonacci_sequence(15)
    print(f"  {sequence}")

    # Interactive mode
    print("\n" + "="*50)
    try:
        n = int(input("\nEnter a position to calculate (or -1 to exit): "))
        if n >= 0:
            result = fibonacci_iterative(n)
            print(f"\nThe Fibonacci number at position {n} is: {result}")
    except ValueError:
        print("Please enter a valid integer.")
    except KeyboardInterrupt:
        print("\n\nExiting...")


if __name__ == "__main__":
    main()
