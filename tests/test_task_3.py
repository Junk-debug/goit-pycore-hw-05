import os
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from task_3 import (
    count_logs_by_level,
    display_log_counts,
    filter_logs_by_level,
    load_logs,
    main,
    parse_log_line,
)

SAMPLE_LOG = (
    "2024-01-22 08:30:01 INFO User logged in successfully.\n"
    "2024-01-22 08:45:23 DEBUG Attempting to connect to the database.\n"
    "2024-01-22 09:00:45 ERROR Database connection failed.\n"
    "2024-01-22 09:15:10 INFO Data export completed.\n"
    "2024-01-22 10:30:55 WARNING Disk usage above 80%.\n"
    "2024-01-22 11:05:00 DEBUG Starting data backup process.\n"
    "2024-01-22 11:30:15 ERROR Backup process failed.\n"
    "2024-01-22 12:00:00 INFO User logged out.\n"
    "2024-01-22 12:45:05 DEBUG Checking system health.\n"
    "2024-01-22 13:30:30 INFO Scheduled maintenance.\n"
)


class TestParseLogLine(unittest.TestCase):

    def test_parses_all_fields(self):
        result = parse_log_line(
            "2024-01-22 08:30:01 INFO User logged in successfully."
        )
        self.assertEqual(result["date"], "2024-01-22")
        self.assertEqual(result["time"], "08:30:01")
        self.assertEqual(result["level"], "INFO")
        self.assertEqual(result["message"], "User logged in successfully.")

    def test_level_is_uppercased(self):
        result = parse_log_line("2024-01-22 08:30:01 info Something happened.")
        self.assertEqual(result["level"], "INFO")

    def test_malformed_line_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_log_line("not a log line")


class TestLoadLogs(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".log")
        os.close(fd)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(SAMPLE_LOG)

    def tearDown(self):
        os.remove(self.path)

    def test_loads_all_lines(self):
        logs = load_logs(self.path)
        self.assertEqual(len(logs), 10)

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_logs("nonexistent_log_file.log")


class TestFilterLogsByLevel(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".log")
        os.close(fd)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(SAMPLE_LOG)
        self.logs = load_logs(self.path)

    def tearDown(self):
        os.remove(self.path)

    def test_filters_by_level(self):
        errors = filter_logs_by_level(self.logs, "ERROR")
        self.assertEqual(len(errors), 2)
        self.assertTrue(all(log["level"] == "ERROR" for log in errors))

    def test_filter_is_case_insensitive(self):
        errors = filter_logs_by_level(self.logs, "error")
        self.assertEqual(len(errors), 2)


class TestCountLogsByLevel(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".log")
        os.close(fd)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(SAMPLE_LOG)
        self.logs = load_logs(self.path)

    def tearDown(self):
        os.remove(self.path)

    def test_counts_match_assignment_example(self):
        counts = count_logs_by_level(self.logs)
        self.assertEqual(
            counts, {"INFO": 4, "DEBUG": 3, "ERROR": 2, "WARNING": 1}
        )


class TestDisplayLogCounts(unittest.TestCase):

    @patch("sys.stdout", new_callable=StringIO)
    def test_prints_each_level_and_count(self, mock_stdout):
        display_log_counts({"INFO": 4, "ERROR": 2})
        output = mock_stdout.getvalue()
        self.assertIn("INFO", output)
        self.assertIn("4", output)
        self.assertIn("ERROR", output)
        self.assertIn("2", output)


class TestMain(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".log")
        os.close(fd)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(SAMPLE_LOG)

    def tearDown(self):
        os.remove(self.path)

    @patch("sys.stdout", new_callable=StringIO)
    def test_prints_summary_table(self, mock_stdout):
        with patch.object(sys, "argv", ["task_3.py", self.path]):
            main()
        output = mock_stdout.getvalue()
        self.assertIn("INFO", output)
        self.assertIn("4", output)

    @patch("sys.stdout", new_callable=StringIO)
    def test_prints_level_details_when_level_given(self, mock_stdout):
        with patch.object(sys, "argv", ["task_3.py", self.path, "error"]):
            main()
        output = mock_stdout.getvalue()
        self.assertIn("Database connection failed.", output)
        self.assertIn("Backup process failed.", output)

    def test_missing_file_exits_with_error(self):
        with patch.object(sys, "argv", ["task_3.py", "nonexistent_log_file.log"]):
            with self.assertRaises(SystemExit):
                main()


if __name__ == "__main__":
    unittest.main()
