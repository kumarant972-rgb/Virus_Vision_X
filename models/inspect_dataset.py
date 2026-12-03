
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent

for folder in [
    PROJECT / "dataset",
    PROJECT / "dataset" / "benign",
    PROJECT / "dataset" / "malware",
    PROJECT / "dataset" / "split",
]:
    print("\nFOLDER:", folder)
    print("EXISTS:", folder.exists())

    if folder.is_dir():
        print("SUBFOLDERS:", [
            x.name for x in folder.iterdir() if x.is_dir()
        ])
