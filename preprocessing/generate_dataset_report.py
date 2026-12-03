from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent

SPLIT_PATH = ROOT / "dataset" / "split"
REPORT_PATH = ROOT / "reports" / "dataset_report.csv"

SUPPORTED = {".png", ".jpg", ".jpeg", ".bmp"}
splits = ["train", "validation", "test"]

REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

# class names come from inside a split folder, not from the split folders themselves
classes = sorted(f.name for f in (SPLIT_PATH / "train").iterdir() if f.is_dir())

rows = []
totals = {s.capitalize(): 0 for s in splits}

print("=" * 60)
print("VIRUS VISION X - DATASET REPORT")
print("=" * 60)

for class_name in classes:
    row = {"Class": class_name}

    for split in splits:
        folder = SPLIT_PATH / split / class_name

        if folder.exists():
            count = sum(
                1 for p in folder.rglob("*")
                if p.is_file() and p.suffix.lower() in SUPPORTED
            )
        else:
            count = 0

        key = split.capitalize()
        row[key] = count
        totals[key] += count

    row["Total"] = sum(row[s.capitalize()] for s in splits)
    rows.append(row)

    print(
        f"{class_name:25}| "
        f"Train:{row['Train']:5} | "
        f"Validation:{row['Validation']:5} | "
        f"Test:{row['Test']:5}"
    )

fieldnames = ["Class", "Train", "Validation", "Test", "Total"]

with open(REPORT_PATH, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    writer.writerow({
        "Class": "TOTAL",
        "Train": totals["Train"],
        "Validation": totals["Validation"],
        "Test": totals["Test"],
        "Total": sum(totals.values()),
    })

print("=" * 60)
print("TOTAL TRAIN     :", totals["Train"])
print("TOTAL VALIDATION:", totals["Validation"])
print("TOTAL TEST      :", totals["Test"])
print("TOTAL DATASET   :", sum(totals.values()))
print("=" * 60)
print("Report saved at :", REPORT_PATH)





