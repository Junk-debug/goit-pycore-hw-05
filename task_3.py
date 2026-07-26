from datetime import datetime
from typing import TypedDict
from collections import Counter
import sys


class Log(TypedDict):
    datetime: datetime
    level: str
    message: str


def parse_log_line(line: str) -> Log:
    parts = line.split(maxsplit=3)
    if len(parts) != 4:
        raise ValueError(f"Malformed log line: {line!r}")

    date, time, level, message = parts
    level = level.upper()
    log_dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M:%S")

    return Log(level=level, message=message, datetime=log_dt)


def load_logs(file_path: str) -> list[Log]:
    logs: list[Log] = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            try:
                logs.append(parse_log_line(line))
            except ValueError as error:
                print(f"Warning: {error}", file=sys.stderr)

    return logs


def filter_logs_by_level(logs: list[Log], level: str) -> list[Log]:
    return list(filter(lambda log: log["level"] == level.upper(), logs))


def count_logs_by_level(logs: list[Log]) -> dict[str, int]:
    counts = Counter(log["level"] for log in logs)
    return dict(counts)


def display_log_counts(counts: dict[str, int]) -> None:
    LEVEL_COLUMN = "Log Level"
    LEVEL_COLUMN_WIDTH = len(LEVEL_COLUMN)

    header_line = f"{LEVEL_COLUMN:<{LEVEL_COLUMN_WIDTH}} | Count"
    separator = "".join("-" if ch != "|" else "|" for ch in header_line)

    print(header_line)
    print(separator)
    for level in sorted(counts):
        print(f"{level:<{LEVEL_COLUMN_WIDTH}} | {counts[level]}")


def display_log_details(logs: list[Log], log_level: str):
    filtered_logs = filter_logs_by_level(logs, log_level)

    if not filtered_logs:
        print(f"No logs found for the level: {log_level}")

    print(f"Log details for level '{log_level}':")
    for log in filtered_logs:
        formatted_dt = log["datetime"].strftime("%Y-%m-%d %H:%M:%S")
        print(f"{formatted_dt} - {log['message']}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python task_3.py <log_file_path> [log_level]")
        sys.exit(1)

    file_path = sys.argv[1]
    log_level = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        logs = load_logs(file_path)
    except FileNotFoundError:
        print("File not found")
        sys.exit(1)

    counts = count_logs_by_level(logs)
    display_log_counts(counts)

    if log_level is not None:
        display_log_details(logs, log_level)


if __name__ == "__main__":
    main()
