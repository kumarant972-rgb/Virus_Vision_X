from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DATASET = PROJECT / "dataset"

for folder in sorted(DATASET.rglob("*")):
    if folder.is_dir():
        images = list(folder.glob("*.png"))
        if images or folder.name in [
            "benign", "malware", "raw",
            "processed", "split", "train",
            "validation", "test"
        ]:
            print(
                folder.relative_to(PROJECT),
                "Images:", len(images)
            )