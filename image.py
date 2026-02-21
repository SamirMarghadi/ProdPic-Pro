"""
Module for processing product images:
- Remove background
- Resize while preserving aspect ratio
- Center on a background image
"""

from PIL import Image
import rembg
import os
import configparser
from typing import Optional


class EditImage:
    """
    A class that handles the entire image editing pipeline:
    open, remove background, resize, center on background, save.
    """

    # Maximum dimension for the input image (to reduce CPU/GPU load)
    MAX_IMAGE_DIMENSION = 1024

    # Shared rembg session (lazy-loaded, reused for all images)
    _session = None

    def __init__(self, img_file: str, new_img_name: str, output_path: str) -> None:
        """
        :param img_file: Path to the source image.
        :param new_img_name: Filename for the output image (e.g., "1.png").
        :param output_path: Directory where the output image will be saved.
        """
        self.img_path = img_file
        self.new_img_name = new_img_name
        self.output_path = output_path
        self.img: Optional[Image.Image] = None
        self.is_open = True

    def open_img(self) -> None:
        """Open the image file and downscale if it's too large."""
        try:
            self.img = Image.open(self.img_path)
            # Downscale large images to reduce memory & computation
            self.img.thumbnail(
                (self.MAX_IMAGE_DIMENSION, self.MAX_IMAGE_DIMENSION),
                Image.LANCZOS
            )
        except (IOError, SyntaxError) as e:
            self.is_open = False
            print(f"Error: Cannot open image {self.img_path} – {e}")

    def remove_bg_img(self) -> None:
        """
        Remove background using rembg.
        Uses a shared session with the lighter model 'u2netp' for speed.
        """
        try:
            # Create the session once and reuse it
            if EditImage._session is None:
                print("Loading background removal model (first time only)...")
                EditImage._session = rembg.new_session('u2netp')

            self.img = rembg.remove(self.img, session=EditImage._session)
        except Exception as e:
            print(f"Background removal failed for {self.img_path}: {e}")
            # Re-raise so the pipeline can handle it
            raise

    def resize_img(self, target_size: int = 700) -> None:
        """
        Resize the image so that its longer side equals target_size.
        :param target_size: Desired length of the longer side in pixels.
        """
        if self.img is None:
            return

        # Get current dimensions
        orig_width, orig_height = self.img.size

        if orig_width > orig_height:
            # Width is the longer side
            scale = target_size / orig_width
            new_height = int(orig_height * scale)
            new_size = (target_size, new_height)
        else:
            # Height is the longer side (or square)
            scale = target_size / orig_height
            new_width = int(orig_width * scale)
            new_size = (new_width, target_size)

        # Use LANCZOS (high‑quality downsampling filter)
        self.img = self.img.resize(new_size, Image.LANCZOS)

    def center_image_on_background(self) -> None:
        """
        Place the current image centered on a background image.
        The background path is read from config.ini.
        """
        config = configparser.ConfigParser()
        script_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(script_dir, "config.ini")

        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        config.read(config_path)
        bg_rel_path = config.get("image", "bg")  # e.g., "background.png"
        bg_abs_path = os.path.join(script_dir, bg_rel_path)

        if not os.path.exists(bg_abs_path):
            raise FileNotFoundError(f"Background image not found: {bg_abs_path}")

        with Image.open(bg_abs_path) as bg_img:
            # Convert both images to RGBA for transparency support
            if bg_img.mode != "RGBA":
                bg_img = bg_img.convert("RGBA")
            if self.img.mode != "RGBA":
                self.img = self.img.convert("RGBA")

            # Calculate centered position
            pos_x = (bg_img.width - self.img.width) // 2
            pos_y = (bg_img.height - self.img.height) // 2
            position = (pos_x, pos_y)

            # Paste using the image itself as mask (preserves transparency)
            bg_img.paste(self.img, position, self.img)
            self.img = bg_img

    def save_img(self) -> None:
        """Save the final image, overwriting the original if it exists."""
        if self.img is None:
            print("No image to save.")
            return

        # Construct output path
        out_path = os.path.join(self.output_path, self.new_img_name)

        # If the original file still exists (and is not the same as output),
        # remove it to avoid clutter.
        if os.path.exists(self.img_path) and self.img_path != out_path:
            try:
                os.remove(self.img_path)
            except OSError as e:
                print(f"Warning: Could not delete original file {self.img_path}: {e}")

        self.img.save(out_path)
        print(f"Saved: {out_path}")

    def create(self) -> None:
        """Run the full processing pipeline."""
        self.open_img()
        if not self.is_open or self.img is None:
            print(f"Skipping {self.img_path} – image could not be opened.")
            return

        try:
            self.remove_bg_img()
            self.resize_img()
            self.center_image_on_background()
            self.save_img()
        except Exception as e:
            print(f"Error while processing {self.img_path}: {e}")