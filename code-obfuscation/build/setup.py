"""Cython build config for the code-obfuscation demo.

Copies src/csv_reader.py to a local csv_reader.pyx and compiles it into a
native extension module (.so) via Cython. Run from this directory:

    cd code-obfuscation/build
    python setup.py build_ext --inplace

The resulting csv_reader*.so file in this directory can be imported exactly
like the original csv_reader.py module, but contains compiled machine code
instead of Python bytecode -- see ../README.md for what that does and does
not guarantee.
"""

import shutil
from pathlib import Path

from Cython.Build import cythonize
from setuptools import setup

BUILD_DIR = Path(__file__).resolve().parent
SRC_FILE = BUILD_DIR.parent / "src" / "csv_reader.py"
PYX_FILE = BUILD_DIR / "csv_reader.pyx"

shutil.copyfile(SRC_FILE, PYX_FILE)

setup(
    name="csv_reader",
    ext_modules=cythonize(
        str(PYX_FILE),
        compiler_directives={"language_level": "3"},
    ),
)
