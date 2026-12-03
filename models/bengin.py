import hashlib
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCES = [Path(r"C:\Windows\SystemApps","C:\Program Files","C:\Program Files (x86)")]
RAW_DIR = PROJECT_DIR / "dataset" / "benign"/"raw"
IMG_DIR = PROJECT_DIR / "dataset" / "benign"/"images"
EXTENSIONS = {".exe", ".dll"}
MAX_FILES = 500          # match roughly the size of your malware class
MAX_SIZE = 5 * 1024**2    # skip files over 5 MB

RAW_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)


def image_width(size_bytes):
    kb = size_bytes / 1024
    for limit, width in [(10, 32), (30, 64), (60, 128), (100, 256),
                         (200, 384), (500, 512), (1000, 768)]:
        if kb < limit:
            return width
    return 1024


def to_image(data, out_path):
    arr = np.frombuffer(data, dtype=np.uint8)
    width = image_width(len(arr))
    height = len(arr) // width
    if height == 0:
        return False
    Image.fromarray(arr[: width * height].reshape(height, width), "L").save(out_path)
    return True


seen, count = set(), 0
for src in SOURCES:
    for path in src.rglob("*"):
        if count >= MAX_FILES:
            break
        try:
            if path.suffix.lower() not in EXTENSIONS or not path.is_file():
                continue
            if path.stat().st_size > MAX_SIZE:
                continue
            data = path.read_bytes()
        except (PermissionError, OSError):
            continue

        digest = hashlib.sha256(data).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)

        shutil.copy2(path, RAW_DIR / f"{digest[:16]}{path.suffix.lower()}")
        if to_image(data, IMG_DIR / f"{digest[:16]}.png"):
            count += 1

print("Benign images created:", count)
print("Saved to:", IMG_DIR)