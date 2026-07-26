import sys
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from task_4 import (
    add_contact,
    change_contact,
    input_error,
    main,
    parse_input,
    show_all,
    show_phone,
)


class TestParseInput(unittest.TestCase):

    def test_splits_command_and_args(self):
        command, args = parse_input("add John 1234567890")
        self.assertEqual(command, "add")
        self.assertEqual(args, ["John", "1234567890"])

    def test_command_without_args(self):
        command, args = parse_input("hello")
        self.assertEqual(command, "hello")
        self.assertEqual(args, [])

    def test_command_is_case_insensitive(self):
        command, args = parse_input("HELLO")
        self.assertEqual(command, "hello")


class TestInputError(unittest.TestCase):

    def test_catches_value_error(self):
        @input_error
        def handler(args, contacts):
            raise ValueError

        self.assertIsInstance(handler([], {}), str)

    def test_catches_index_error(self):
        @input_error
        def handler(args, contacts):
            raise IndexError

        self.assertIsInstance(handler([], {}), str)

    def test_catches_key_error(self):
        @input_error
        def handler(args, contacts):
            raise KeyError("missing")

        self.assertIsInstance(handler([], {}), str)

    def test_returns_value_when_no_error(self):
        @input_error
        def handler(args, contacts):
            return "ok"

        self.assertEqual(handler([], {}), "ok")

    def test_does_not_propagate_exceptions(self):
        @input_error
        def handler(args, contacts):
            raise KeyError

        try:
            handler([], {})
        except Exception as error:
            self.fail(f"input_error should swallow the exception, raised {error!r}")


class TestAddContact(unittest.TestCase):

    def test_adds_new_contact(self):
        contacts = {}
        result = add_contact(["John", "1234567890"], contacts)
        self.assertIsInstance(result, str)
        self.assertEqual(contacts, {"John": "1234567890"})

    def test_missing_arguments_does_not_raise(self):
        contacts = {}
        result = add_contact([], contacts)
        self.assertIsInstance(result, str)
        self.assertEqual(contacts, {})

    def test_missing_phone_does_not_raise(self):
        contacts = {}
        result = add_contact(["John"], contacts)
        self.assertIsInstance(result, str)
        self.assertEqual(contacts, {})


class TestChangeContact(unittest.TestCase):

    def test_updates_existing_contact(self):
        contacts = {"John": "1234567890"}
        result = change_contact(["John", "0987654321"], contacts)
        self.assertEqual(contacts["John"], "0987654321")
        self.assertIsInstance(result, str)

    def test_unknown_contact_does_not_raise(self):
        contacts = {}
        result = change_contact(["Ghost", "0987654321"], contacts)
        self.assertNotIn("Ghost", contacts)
        self.assertIsInstance(result, str)


class TestShowPhone(unittest.TestCase):

    def test_returns_phone_for_existing_contact(self):
        contacts = {"John": "1234567890"}
        self.assertEqual(show_phone(["John"], contacts), "1234567890")

    def test_unknown_contact_does_not_raise(self):
        result = show_phone(["Ghost"], {})
        self.assertIsInstance(result, str)

    def test_missing_argument_does_not_raise(self):
        result = show_phone([], {})
        self.assertIsInstance(result, str)


class TestShowAll(unittest.TestCase):

    def test_lists_all_contacts(self):
        contacts = {"John": "1234567890", "Jane": "0987654321"}
        result = show_all([], contacts)
        self.assertIn("John", result)
        self.assertIn("Jane", result)


class TestMainLoop(unittest.TestCase):

    @patch(
        "builtins.input",
        side_effect=[
            "add",
            "add Bob",
            "add Jime 0501234356",
            "phone",
            "phone Ghost",
            "all",
            "exit",
        ],
    )
    @patch("sys.stdout", new_callable=StringIO)
    def test_full_session_never_crashes(self, mock_stdout, mock_input):
        main()
        output = mock_stdout.getvalue()
        self.assertIn("Jime: 0501234356", output)
        self.assertIn("Good bye!", output)

    @patch("builtins.input", side_effect=["unknowncmd", "exit"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_invalid_command_message(self, mock_stdout, mock_input):
        main()
        self.assertIn("Invalid command.", mock_stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
