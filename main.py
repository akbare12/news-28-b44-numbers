import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")

os.makedirs(os.path.dirname(DST) or ".", exist_ok=True)
shutil.copyfile(SRC, DST)
print("copied", SRC, "->", DST, os.path.getsize(DST), "bytes")
