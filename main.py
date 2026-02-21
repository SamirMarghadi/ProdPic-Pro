"""
Main script to batch process all images in a directory tree.
"""

import os
import time
import gc
from image import EditImage

# Supported image file extensions (lowercase)
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff'}


def list_all_image_paths(root_dir: str):
    """
    Walk through root_dir recursively and return paths of all files
    with a supported image extension.
    """
    image_paths = []
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext in IMAGE_EXTENSIONS:
                full_path = os.path.join(dirpath, filename)
                image_paths.append(full_path)
    return image_paths


def main():
    input_path = input("Enter the root directory path: ").strip()

    if not os.path.isdir(input_path):
        print("Error: Provided path is not a valid directory.")
        return

    file_paths = list_all_image_paths(input_path)
    total = len(file_paths)
    print(f"Found {total} image(s) to process.\n")

    for idx, file in enumerate(file_paths, start=1):
        print(f"[{idx}/{total}] Processing: {file}")
        start_time = time.time()

        # Output filename: just the index + .png (you can change naming logic)
        # We'll place output in the same folder as the original.
        output_dir = os.path.dirname(file)
        new_name = f"{idx}.png"

        try:
            img_processor = EditImage(file, new_name, output_dir)
            img_processor.create()
        except Exception as e:
            print(f"!! Unhandled error for {file}: {e}")

        elapsed = time.time() - start_time
        print(f"   Completed in {elapsed:.2f} seconds.\n")

        # Small delay to let the system cool down
        time.sleep(1.5)
        # Force garbage collection to free memory
        gc.collect()

    print("All done.")


if __name__ == "__main__":
    main()