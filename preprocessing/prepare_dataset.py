import os
from PIL import Image

from src.dataset_inspector import DATASET_PATH

DATASET_PATH="D:\project work\Virus_Vision_X\dataset\malware"

total_images = 0
total_corrupted=0

print("="*50)
print("VIRUS_VISION_X - DATASET INSPECTOR")
print("="*50)

for folder in os.listdir(DATASET_PATH):
    folder_path = os.path.join(DATASET_PATH, folder)

    if not os.path.isdir(folder_path):
        continue

    count=0
    corrupted=0

    for file in os.listdir(folder_path):
        file_path=os.path.join(folder_path,file)

        try:
            with Image.open(file_path) as img:
                img.verify()
                count+=1

        except Exception:
            corrupted+=1
            
    total_images+=count
    total_corrupted+=corrupted

    print(f"{folder:25} | Images: {count} | Corrupted: {corrupted}")

    print("="*50)
    print("TOTAL VALID IMAGES: ", total_images)
    print("TOTAL CORRUPTED: ", total_corrupted)
    print("="*50)
