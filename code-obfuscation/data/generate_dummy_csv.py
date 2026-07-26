"""Generates a dummy CSV (id, name, value, date columns) used to exercise csv_reader.

Usage:
    python generate_dummy_csv.py [output_path] [--rows N]
"""

import argparse
import csv
import random
import string
from datetime import date, timedelta

DEFAULT_ROWS = 500
DEFAULT_OUTPUT = "sample.csv"


def _random_name():
    return "".join(random.choices(string.ascii_uppercase, k=1) + random.choices(string.ascii_lowercase, k=7))


def generate_rows(rows):
    start_date = date(2024, 1, 1)
    for i in range(1, rows + 1):
        yield {
            "id": i,
            "name": _random_name(),
            "value": round(random.uniform(0, 1000), 2),
            "date": (start_date + timedelta(days=random.randint(0, 365))).isoformat(),
        }


def write_csv(output_path, rows):
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "value", "date"])
        writer.writeheader()
        for row in generate_rows(rows):
            writer.writerow(row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a dummy CSV for the obfuscation demo.")
    parser.add_argument("output_path", nargs="?", default=DEFAULT_OUTPUT, help="Output CSV path")
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS, help="Number of rows to generate")
    args = parser.parse_args()

    write_csv(args.output_path, args.rows)
    print(f"Wrote {args.rows} rows to {args.output_path}")
