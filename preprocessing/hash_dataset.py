import hashlib
import csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_DIR / "dataset" / "processed"
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "hash_report.csv"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def calculate_hash(file_path):
    sha256 = hashlib.sha256()
    relative_name = str(file_path.relative_to(DATASET_DIR))

    try:
        with open(file_path, "rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                sha256.update(chunk)
        return relative_name, sha256.hexdigest(), "OK"
    except Exception as error:
        return relative_name, "", str(error)


def main():
    images = [
        path for path in DATASET_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]
    print("Total images found:", len(images))

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(calculate_hash, images))

    seen_hashes = {}
    unique_count = 0
    duplicate_count = 0

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["File", "SHA256", "Status", "Duplicate_Of"])

        for file_name, file_hash, status in results:
            duplicate_of = ""

            if status == "OK":
                if file_hash in seen_hashes:
                    status = "DUPLICATE"
                    duplicate_of = seen_hashes[file_hash]
                    duplicate_count += 1
                else:
                    seen_hashes[file_hash] = file_name
                    status = "UNIQUE"
                    unique_count += 1

            writer.writerow([file_name, file_hash, status, duplicate_of])

    print("\nHASHING COMPLETED")
    print("Total images found:", len(images))
    print("Unique images found:", unique_count)
    print("Duplicate images found:", duplicate_count)
    print("Report saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()