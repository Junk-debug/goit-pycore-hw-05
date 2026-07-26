import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from task_1 import caching_fibonacci


class TestCachingFibonacci(unittest.TestCase):

    def test_returns_callable(self):
        fib = caching_fibonacci()
        self.assertTrue(callable(fib))

    def test_base_cases(self):
        fib = caching_fibonacci()
        self.assertEqual(fib(0), 0)
        self.assertEqual(fib(1), 1)

    def test_negative_input_returns_zero(self):
        fib = caching_fibonacci()
        self.assertEqual(fib(-5), 0)

    def test_assignment_examples(self):
        fib = caching_fibonacci()
        self.assertEqual(fib(10), 55)
        self.assertEqual(fib(15), 610)

    def test_known_sequence(self):
        fib = caching_fibonacci()
        expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
        actual = [fib(n) for n in range(10)]
        self.assertEqual(actual, expected)

    def test_cache_is_isolated_per_call(self):
        fib_a = caching_fibonacci()
        fib_a(10)
        fib_b = caching_fibonacci()
        self.assertEqual(fib_b(5), 5)

    def test_large_value_does_not_raise_recursion_error(self):
        fib = caching_fibonacci()
        try:
            fib(300)
        except RecursionError:
            self.fail(
                "caching_fibonacci should handle n=300 without exceeding "
                "recursion depth"
            )


if __name__ == "__main__":
    unittest.main()
