#!/usr/bin/env bash
# Demonstrates the practical effect of the obfuscation: the .py source is
# trivially readable as text, while the compiled .so contains machine code
# with no recoverable Python source or bytecode via simple text inspection.
#
# This is NOT proof the .so is un-reverse-engineerable -- it only shows that
# `cat`, `strings`, and `hexdump` -- the cheapest, most common ways someone
# skims a file for secrets -- come away empty-handed. See README.md.
#
# Usage: ./demonstrate_reversibility.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_FILE="$SCRIPT_DIR/src/csv_reader.py"
SO_FILE="$(find "$SCRIPT_DIR/build" -maxdepth 1 -name 'csv_reader*.so' | sort | head -n1)"

if [[ -z "${SO_FILE}" ]]; then
    echo "No compiled csv_reader*.so found in $SCRIPT_DIR/build/" >&2
    echo "Build it first: cd build && python setup.py build_ext --inplace" >&2
    exit 1
fi

echo "=============================================================="
echo "1. Plain .py source -- fully readable with 'cat'"
echo "=============================================================="
cat "$SRC_FILE"

echo
echo "=============================================================="
echo "2. Compiled .so -- 'cat' produces binary garbage"
echo "=============================================================="
head -c 300 "$SO_FILE"
echo
echo "(truncated to first 300 bytes; the rest is more of the same)"

echo
echo "=============================================================="
echo "3. Compiled .so -- 'strings' finds symbol names, not source"
echo "=============================================================="
echo "Occurrences of Python source keywords/logic in the .so:"
if strings "$SO_FILE" | grep -E "read_and_count|pd\.read_csv|Record count" ; then
    echo "^ these are symbol/string-literal names Cython embeds for introspection,"
    echo "  not reconstructable source code or logic."
else
    echo "(no direct source snippets found)"
fi

echo
echo "=============================================================="
echo "4. Compiled .so -- 'hexdump' shows machine code, not Python"
echo "=============================================================="
if command -v hexdump >/dev/null 2>&1; then
    head -c 320 "$SO_FILE" | hexdump -C
else
    echo "(hexdump not installed, falling back to 'od -A x -t x1z')"
    head -c 320 "$SO_FILE" | od -A x -t x1z
fi

echo
echo "=============================================================="
echo "Summary"
echo "=============================================================="
echo "src/csv_reader.py : $(wc -c < "$SRC_FILE") bytes, plain UTF-8 text, fully readable."
echo "$(basename "$SO_FILE") : $(wc -c < "$SO_FILE") bytes, ELF binary, no readable source via cat/strings."
echo
echo "This raises the bar from 'decompile the .pyc in seconds with uncompyle6'"
echo "to 'reverse-engineer x86-64 machine code' -- a real deterrent, but still"
echo "reversible with tools like Ghidra/IDA. See README.md for details."
