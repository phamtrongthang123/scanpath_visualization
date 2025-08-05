# /// script
# dependencies = [
#     "opencv-python",
#     "numpy",
#     "pillow",
#     "fire",
# ]
# ///

import cv2
import fire
import numpy as np
from PIL import Image


def plot_jet(image, mask):
    """
    Apply jet colormap visualization to overlay mask on image.

    Args:
        image: Input image (PIL Image or numpy array)
        mask: Input mask (PIL Image or numpy array)

    Returns:
        PIL Image with jet colormap overlay
    """
    if type(mask) is not np.ndarray:
        mask = np.array(mask)
    if type(image) is not np.ndarray:
        image = np.array(image)

    mask2 = cv2.applyColorMap(np.uint8(mask), cv2.COLORMAP_JET)
    mask2 = mask2.astype(float) + image.astype(float)
    mask2 = mask2 / mask2.max() * 255.0
    mask2 = mask2.astype(np.uint8)
    mask2[:, :, [2, 0]] = mask2[:, :, [0, 2]]

    return Image.fromarray(mask2)


def main(image, mask, output, size=224):
    """
    Apply jet colormap visualization to overlay mask on image.

    Args:
        image: Path to input image file
        mask: Path to input mask file
        output: Path to output image file
        size: Resize images to this size (default: 224)
    """
    # Load image and mask
    sample_image = Image.open(image).convert("RGB")
    sample_image = sample_image.resize((size, size))

    sample_mask = Image.open(mask).convert("RGB")
    sample_mask = sample_mask.resize((size, size))

    print(f"Image size: {sample_image.size}")
    print(f"Mask size: {sample_mask.size}")

    # Apply the jet colormap visualization
    result = plot_jet(sample_image, sample_mask)

    # Save the result
    result.save(output)
    print(f"Result saved to: {output}")


if __name__ == "__main__":
    fire.Fire(main)
