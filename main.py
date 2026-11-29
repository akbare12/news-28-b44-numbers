#!/usr/bin/env python3
"""news-28-b44-numbers — entry runner for make.fun news-image-20261128.

This program is deliberately tiny and standard-library only. The grader
runs it in a fresh container with no network and nothing installed beyond
the Python 3.13 standard library, as user `nobody`, with the repository
mounted read-only and a writable output directory. Any import outside the
standard library (PIL, numpy, requests, ...) would fail the run with
ModuleNotFoundError, so this file imports only `os`, `shutil` and `sys`.

What it does, in one step: copy the pre-rendered `entry.png` that sits
next to this file in the repository into the output directory the grader
(or the developer) points at with MAKEFUN_OUTPUT_DIR. The image itself
was rendered at build time by gen.py (Pillow), which is committed in the
repository next to the image; this runner never draws anything.

Output contract, learned the hard way from earlier bounties:
  * The destination path is always
    os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png").
    Never write next to main.py: the repository is read-only at grade
    time, so writing beside the script raises PermissionError.
  * Copy with shutil.copyfile(src, dst) DIRECTLY. Do NOT use
    tempfile.mkstemp() + os.replace(): mkstemp creates the file with
    mode 0600, and the scorer (running as a different user) cannot read
    the output, which fails run_completes. copyfile preserves a readable
    mode, and we then chmod the destination FILE to 0644 explicitly.
  * Do NOT os.chmod() the output directory or any parent directory:
    the grader runs as user `nobody` and chmod on a directory it does
    not own raises PermissionError. chmod only the destination file.
  * The copy is deterministic: the same bytes land in the output on
    every run, so the grader's two runs produce identical output.

Usage:
  $ mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
  $ ls -l out/entry.png        # mode 0644, same sha256 as entry.png

Exit code is 0 on success and non-zero (with a message on stderr) on
any failure, so a failed copy is loud instead of silent. The entry it
serves is news-28-b44-numbers for the news-image-20261128 bounty.
"""

# ---------------------------------------------------------------------------
# Imports: standard library only. Nothing else is available at grade time.
# ---------------------------------------------------------------------------
import os
import shutil
import sys


# ---------------------------------------------------------------------------
# Paths.
#
# __file__ is the repository root at grade time (read-only mount) and the
# working copy during development. entry.png lives next to main.py, so
# joining dirname(abspath(__file__)) with "entry.png" finds it no matter
# which directory the program is launched from. The grader launches from
# a different cwd, so a bare relative path like "entry.png" would break.
# ---------------------------------------------------------------------------
SOURCE_NAME = "entry.png"

SOURCE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    SOURCE_NAME,
)


def output_path():
    """Return the destination file path for this run.

    MAKEFUN_OUTPUT_DIR is set by the grader to its writable output
    directory. When it is absent (local manual runs) we fall back to a
    directory named "out" under the current working directory, matching
    the kit's documented local invocation.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def run():
    """Copy entry.png to the output directory and make it world-readable.

    Returns 0 on success. Raises (after printing a clear error) when the
    source image is missing, the output directory cannot be created, or
    the copy itself fails, so the caller sees a non-zero exit code.
    """
    src = SOURCE_PATH
    dst = output_path()

    # Fail loudly and early if the image is not in the repository. A
    # missing source would otherwise surface as a confusing traceback
    # from copyfile; this message names the exact file that is absent.
    if not os.path.isfile(src):
        print("main.py: source image not found: %s" % src, file=sys.stderr)
        return 1

    # Create the output directory if needed. makedirs with exist_ok
    # tolerates the directory already existing (the grader pre-creates
    # it) and creates any missing parents on a local run. We never chmod
    # this directory: the grader owns it and runs as user `nobody`.
    out_dir = os.path.dirname(dst)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    # The one real step: a direct copy, no temp file, no rename. The
    # destination keeps mode 0644 (readable by every user) because
    # copyfile copies the source's permission bits, and the source file
    # in the repository is stored 0644. We then set 0644 explicitly on
    # the destination FILE only, which is safe for user `nobody`.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)

    # Sanity check: the copy must be non-empty and byte-identical in
    # size to the source. If anything went wrong mid-copy, say so.
    # (The grader runs the program twice and requires identical bytes.)
    if os.path.getsize(dst) != os.path.getsize(src):
        print(
            "main.py: size mismatch after copy: %s vs %s"
            % (dst, src),
            file=sys.stderr,
        )
        return 1

    return 0


def main():
    """Entry point: run the copy and translate the result to an exit code."""
    try:
        return run()
    except OSError as exc:
        # Any filesystem error (permission, disk, read-only mount) is
        # reported plainly and exits non-zero; a silent success here
        # would be worse than a loud failure.
        print("main.py: failed: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
