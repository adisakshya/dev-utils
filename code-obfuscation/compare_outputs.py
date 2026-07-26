"""Compares CLI output from src/csv_reader.py against the compiled .so module.

Runs the plain Python script as a subprocess (CLI mode) and imports the
Cython-compiled extension module (import mode) against the same CSV file,
captures stdout from both, and asserts they are identical.

Usage:
    python compare_outputs.py [csv_path]
"""

import argparse
import contextlib
import importlib.util
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_SCRIPT = ROOT / "src" / "csv_reader.py"
BUILD_DIR = ROOT / "build"
DEFAULT_CSV = ROOT / "data" / "sample.csv"


def run_cli(csv_path):
    result = subprocess.run(
        [sys.executable, str(SRC_SCRIPT), str(csv_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def run_compiled(csv_path):
    candidates = sorted(BUILD_DIR.glob("csv_reader*.so"))
    if not candidates:
        raise FileNotFoundError(
            f"No compiled csv_reader*.so found in {BUILD_DIR}. "
            "Build it first: cd build && python setup.py build_ext --inplace"
        )
    module_path = candidates[0]

    # Compiled extension modules embed a fixed PyInit_<name> entry point, so
    # the loader name here must match the module name it was compiled as.
    spec = importlib.util.spec_from_file_location("csv_reader", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        module.read_and_count(str(csv_path))
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(
        description="Diff stdout of the CLI script vs. the compiled .so import."
    )
    parser.add_argument("csv_path", nargs="?", default=str(DEFAULT_CSV))
    args = parser.parse_args()

    if not Path(args.csv_path).exists():
        raise FileNotFoundError(
            f"{args.csv_path} not found. Generate it first: "
            "python data/generate_dummy_csv.py data/sample.csv"
        )

    cli_output = run_cli(args.csv_path)
    compiled_output = run_compiled(args.csv_path)

    print("CLI (.py) output:    ", cli_output.strip())
    print("Import (.so) output: ", compiled_output.strip())

    assert cli_output == compiled_output, (
        "Outputs differ!\n"
        f"  CLI:      {cli_output!r}\n"
        f"  Compiled: {compiled_output!r}"
    )
    print("MATCH: CLI and compiled outputs are identical.")


if __name__ == "__main__":
    main()
