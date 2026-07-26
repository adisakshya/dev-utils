"""Trivial pandas-based CSV reader used to demonstrate the obfuscation pipeline.

Supports two usage modes:
  1. CLI:    python csv_reader.py <csv_path>
  2. Import: from csv_reader import read_and_count; read_and_count(csv_path)

Both modes print (and return) the same "Record count: <n>" line, which is
exactly what compare_outputs.py diffs between the plain .py file and the
compiled .so extension.
"""

import argparse

import pandas as pd


def read_and_count(csv_path):
    df = pd.read_csv(csv_path)
    count = len(df)
    print(f"Record count: {count}")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Count records in a CSV file.")
    parser.add_argument("csv_path", help="Path to the CSV file to read")
    args = parser.parse_args()

    read_and_count(args.csv_path)
