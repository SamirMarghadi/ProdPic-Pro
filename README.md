# Product Picture Professional (ProdPic Pro)

A Python script that batch‑processes product images: removes the background, resizes them while preserving aspect ratio, and centers them on a custom background. Ideal for e‑commerce, catalogues, or social media.

## Features

- 📦 **Batch processing** – recursively scans a folder and processes all supported images.
- 🧹 **Automatic background removal** – uses `rembg` with a light, fast model (`u2netp`).
- 📏 **Intelligent resizing** – scales images so the longer side fits a specified size (default 450px).
- 🖼️ **Centered on a background** – places each product image on a user‑provided background (e.g., a branded template).
- 💾 **Overwrites originals** – saves the result as a PNG in the same folder (original can be kept if desired).
- 🔧 **Thermal‑safe** – downscales large images before processing, adds delays, and forces garbage collection to prevent overheating.
- ✅ **Fully compatible** – works with Python 3.13+, Pillow 10+, and rembg 2.0+.

## Requirements

- Python 3.8 or higher (tested on 3.13)
- [Pillow](https://python-pillow.org/) – image manipulation
- [rembg](https://github.com/danielgatis/rembg) – background removal
- (Optional) A GPU is helpful but not required – the script works on CPU.

## Installation

1. **Clone the repository** (or download the files):
   ```bash
   git clone https://github.com/yourusername/product-image-processor.git
   cd product-image-processor
   ```

2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install the required packages**:
   ```bash
   pip install Pillow rembg
   ```

4. **Place your background image** in the same folder as `image.py` and name it `background.png` (or update `config.ini` accordingly).  
   The background image should ideally have a transparent area or a solid colour where the product will be placed – the script centres the product and pastes it with its transparency.

## Configuration

Edit `config.ini` to point to your background image:

```ini
[image]
bg = background.png
```

The background file must be in the same directory as `image.py`. You can change the filename/path as needed.

## Usage

1. **Prepare your input folder** – place all product images (jpg, png, webp, etc.) inside a folder. The script will process them recursively, so you can organise them in subfolders.

2. **Run the script**:
   ```bash
   python main.py
   ```

3. **Enter the root directory** when prompted. For example:
   ```
   Enter the root directory path: C:\Users\YourName\Desktop\product_images
   ```

4. **Wait for processing**. The script will:
   - Show a progress indicator (`[1/45] Processing: ...`).
   - On the first run, download the `u2netp` model (approx. 50 MB). This happens only once.
   - For each image: remove background, resize, center on background, and save as `{index}.png` in the same folder as the original.
   - Delete the original file after successful processing (optional – see Customisation).

5. **Check the output** – each original folder now contains a numbered PNG file with the processed image.

## How It Works

1. **`EditImage` class** (`image.py`):
   - `open_img()` – loads the image and downscales it if larger than 1024 px (to reduce CPU/GPU load).
   - `remove_bg_img()` – uses a shared `rembg` session with the `u2netp` model to remove the background.
   - `resize_img()` – scales the image so its longer side equals 450 px (configurable).
   - `center_image_on_background()` – loads the background, ensures both images are RGBA, and pastes the product centred.
   - `save_img()` – saves the final image and optionally deletes the original.

2. **Batch processing** (`main.py`):
   - Walks through the input directory and collects all files with image extensions.
   - Processes each image sequentially, with a short delay and garbage collection between them to prevent overheating.
   - Handles errors gracefully and continues with the next image.

## Customisation

You can easily tweak the script to suit your needs:

- **Change the target size** – modify the `target_size` parameter in `resize_img()` (default 450).
- **Use a different `rembg` model** – replace `'u2netp'` with `'u2net'` (more accurate but slower), `'u2net_human_seg'`, etc. See [rembg models](https://github.com/danielgatis/rembg#models).
- **Keep the original files** – comment out the `os.remove` lines in `save_img()`.
- **Adjust downscaling limit** – change `MAX_IMAGE_DIMENSION` in `image.py`.
- **Change output naming** – edit the `new_name` variable in `main.py` (e.g., use original filename + `_processed.png`).
- **Remove thermal safeguards** – if you’re on a powerful, well‑cooled machine, you can delete the `time.sleep` and `gc.collect` calls in the loop.

## Troubleshooting

| Problem | Solution |
|--------|----------|
| `module 'PIL.Image' has no attribute 'ANTIALIAS'` | Update your code to use `Image.LANCZOS` (already done in this script). |
| `new_session() got multiple values for argument 'model_name'` | Use a session object, not a string (fixed in this version). |
| `'str' object has no attribute 'predict'` | The same as above – use a session. |
| Background removal is slow | Use a smaller model (`u2netp` is the default here) or reduce `MAX_IMAGE_DIMENSION`. |
| PC shuts down during processing | The script now downscales and adds delays. Ensure proper ventilation and consider using a laptop cooling pad. |
| Images are not centred correctly | Make sure the background image is in RGBA mode (it will be converted automatically). The product image must have transparency after background removal. |

## License

This project is licensed under the MIT License – feel free to use and modify it for your own purposes.

---

**Enjoy processing your product images!** If you have suggestions or issues, please open an issue on GitHub.