# Python-to-Native Compilation as Obfuscation

A demonstration of compiling a Python module to a native extension (`.so`)
with [Cython](https://cython.org/) as a stronger alternative to
bytecode-based "obfuscation" (`.pyc` files, PyArmor-style bytecode
scrambling, etc).

## What this achieves

Shipping raw `.py` files (or even `.pyc` bytecode) means anyone who receives
the file can read your source, or trivially decompile it — tools like
`uncompyle6`/`decompyle3` turn `.pyc` bytecode back into near-original,
readable Python source in seconds, because Python bytecode is a
high-level, stable, well-documented format designed to be introspected.

Compiling the same module with Cython to a native shared object (`.so`)
changes the artifact you distribute from "Python bytecode for a
Python-specific VM" to "x86-64 machine code" — the same category of binary
produced by compiling C. That closes off the entire class of decompyle-style
tools, which target the CPython bytecode format specifically and have
nothing to work with against an ELF binary. Recovering the logic instead
requires binary reverse engineering (disassemblers/decompilers like Ghidra
or IDA, working through calls into the CPython C API), which is a
categorically higher bar of effort and tooling than pointing `uncompyle6`
at a `.pyc`.

## What this does **not** achieve

**This is not cryptographic and it is not irreversible.** Compiling to
native code is *disassembly-resistant*, not *disassembly-proof*:

- The `.so` is ordinary machine code. Anyone with a disassembler and enough
  time can still recover the control flow and reimplement the logic — they
  just can't get your original source back verbatim, and it costs them a lot
  more effort than decompiling bytecode.
- Cython still embeds plenty of metadata for interoperability with the
  Python runtime (function/module names, docstrings, type signatures,
  reference-counting calls into the CPython C API), which shows up readily
  under `strings`. That metadata narrows down what a reverse engineer is
  looking at, even if it doesn't hand them the algorithm.
- Anything the program does at runtime — network requests, file writes,
  values it prints — is still observable by simply running it, regardless
  of how the binary was produced.
- This does not protect secrets embedded in the source (API keys,
  credentials). Compiling code is not a substitute for not hardcoding
  secrets.

In short: treat this as *raising the cost of casual copying/tampering*, not
as a way to make proprietary logic unrecoverable.

## Prerequisites

Building the native extension requires a C compiler toolchain and the
`Cython` package, in addition to `pandas` for the demo script itself:

- `gcc` (or another C compiler `setuptools` can find) and Python
  development headers
  - Debian/Ubuntu: `sudo apt-get install build-essential python3-dev`
  - macOS: Xcode Command Line Tools (`xcode-select --install`)
- Python packages: `pip install pandas Cython setuptools`
- `strings` and either `hexdump` or `od` (used by `demonstrate_reversibility.sh`;
  it falls back to `od` automatically if `hexdump` isn't installed)

Check for a compiler before starting:

```bash
gcc --version || cc --version
```

If no compiler is available, install one first — Cython's `build_ext` step
will fail without it. Everything under `src/` still runs as plain Python
with just `pandas` installed; only the compiled `.so` step needs the
toolchain.

## Structure

```
code-obfuscation/
├── README.md
├── src/
│   └── csv_reader.py            # pandas script: CLI + importable function
├── data/
│   └── generate_dummy_csv.py    # generates ~500 rows of dummy data
├── build/
│   └── setup.py                 # Cython build config (the .so is built locally)
├── compare_outputs.py           # asserts .py CLI output == .so import output
└── demonstrate_reversibility.sh # cat/strings/hexdump: .py vs .so
```

## Step-by-step: reproduce the build

From `code-obfuscation/`:

1. **Install dependencies**

   ```bash
   pip install pandas Cython setuptools
   ```

2. **Generate dummy input data**

   ```bash
   python data/generate_dummy_csv.py data/sample.csv --rows 500
   ```

3. **Compile `src/csv_reader.py` to a native extension**

   `setup.py` copies `src/csv_reader.py` to `build/csv_reader.pyx` and
   compiles it in place:

   ```bash
   cd build
   python setup.py build_ext --inplace
   cd ..
   ```

   This produces a file like `build/csv_reader.cpython-311-x86_64-linux-gnu.so`.

4. **Verify the compiled module behaves identically to the source**

   ```bash
   python compare_outputs.py data/sample.csv
   ```

   This runs `src/csv_reader.py <csv>` as a subprocess (CLI mode), imports
   the compiled `.so` directly and calls `read_and_count(csv)` (import
   mode), captures `stdout` from both, and asserts they're identical.

5. **See the difference in what's recoverable from each artifact**

   ```bash
   ./demonstrate_reversibility.sh
   ```

   This `cat`s the `.py` source (fully readable), then runs `cat`,
   `strings`, and `hexdump` against the `.so` to show that no readable
   Python source or bytecode comes back — just an ELF binary and a handful
   of embedded symbol names.

## Build locally before running the demo

No compiled binary is committed. A `.so` is specific to one Python version,
operating system and CPU architecture, so it would not load on most other
machines. Run the build in step 3 first; `compare_outputs.py` and
`demonstrate_reversibility.sh` both stop with a message telling you to build
if no `build/csv_reader*.so` exists. Build outputs (`.pyx`, `.c`, `.so`,
`egg-info`) are ignored by git, and `setup.py` and `src/` stay tracked.

Platform limits: the demo was checked on Linux with gcc. `strings`,
`hexdump`/`od` and the `.so` suffix are Linux-style; on macOS or Windows the
extension suffix and tooling differ, and the script is untested there.
