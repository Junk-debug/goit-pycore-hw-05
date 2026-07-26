import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from task_2 import generator_numbers, sum_profit


class TestGeneratorNumbers(unittest.TestCase):

    def test_returns_generator(self):
        result = generator_numbers("Text 10.5 more")
        self.assertTrue(hasattr(result, "__next__"))

    def test_extracts_all_numbers(self):
        text = "Numbers: 1000.01 27.45 324.00 here."
        result = list(generator_numbers(text))
        self.assertEqual(result, [1000.01, 27.45, 324.00])

    def test_ignores_integers_without_decimal_point(self):
        text = "Value 42 and 3.14 are different."
        result = list(generator_numbers(text))
        self.assertEqual(result, [3.14])

    def test_no_numbers_returns_empty(self):
        result = list(generator_numbers("No numbers here."))
        self.assertEqual(result, [])

    def test_number_at_start_of_text(self):
        result = list(generator_numbers("1000.01 is the total."))
        self.assertEqual(result, [1000.01])

    def test_number_at_end_of_text(self):
        result = list(generator_numbers("The total is 1000.01"))
        self.assertEqual(result, [1000.01])


class TestSumProfit(unittest.TestCase):

    def test_assignment_example(self):
        text = (
            "Загальний дохід працівника складається з декількох частин: "
            "1000.01 як основний дохід, доповнений додатковими "
            "надходженнями 27.45 і 324.00 доларів."
        )
        self.assertAlmostEqual(sum_profit(text, generator_numbers), 1351.46)

    def test_sums_using_provided_generator_function(self):
        calls = []

        def fake_generator(text):
            calls.append(text)
            yield 1.5
            yield 2.5

        result = sum_profit("irrelevant", fake_generator)
        self.assertEqual(result, 4.0)
        self.assertEqual(calls, ["irrelevant"])

    def test_no_numbers_returns_zero(self):
        self.assertEqual(sum_profit("No numbers here.", generator_numbers), 0)


if __name__ == "__main__":
    unittest.main()
