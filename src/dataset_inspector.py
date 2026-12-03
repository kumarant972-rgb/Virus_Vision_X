from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path("D:\project work\Virus_Vision_X\dataset\malware").resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "dataset"
REPORT_PATH = PROJECT_ROOT / "reports"

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".gif"}


def count_images(folder):
    return sum(
        1 for file in folder.rglob("*")
        if file.is_file() and file.suffix.lower() in IMAGE_EXTENSIONS
    )


def inspect_dataset():

    print("=" * 55)
    print("          VIRUS VISION X DATASET INSPECTOR")
    print("=" * 55)

    malware_path = DATASET_PATH / "malware"
    benign_path = DATASET_PATH / "benign"

    if not malware_path.exists() or not benign_path.exists():
        print("Error: malware or benign folder not found.")
        return

    total_malware = 0
    class_counts = Counter()

    print("\n[MALWARE FAMILIES]\n")

    for folder in sorted(malware_path.iterdir()):

        if folder.is_dir():
            count = count_images(folder)
            class_counts[folder.name] = count
            total_malware += count

            print(f"{folder.name:<25} : {count}")

    total_benign = count_images(benign_path)
    total_dataset = total_malware + total_benign

    print("\n" + "-" * 55)
    print(f"Malware Families : {len(class_counts)}")
    print(f"Malware Images   : {total_malware}")
    print(f"Benign Images    : {total_benign}")
    print(f"Total Images     : {total_dataset}")
    print("=" * 55)

    REPORT_PATH.mkdir(parents=True, exist_ok=True)

    report_file = REPORT_PATH / "class_counts.csv"

    with report_file.open("w", encoding="utf-8") as file:

        file.write("Category,Image_Count\n")

        for name, count in class_counts.items():
            file.write(f"{name},{count}\n")

        file.write(f"Benign,{total_benign}\n")
        file.write(f"Total_Malware,{total_malware}\n")
        file.write(f"Total_Dataset,{total_dataset}\n")

    print("\nCSV report saved successfully!")


if __name__ == "__main__":
    inspect_dataset()