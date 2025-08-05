# /// script
# dependencies = [
#     "fire",
#     "opencv-python",
#     "numpy",
#     "scipy",
# ]
# ///

import os

import cv2
import fire
import numpy as np
from scipy import ndimage


def main(
    input,
    fixations,
    output="default",
    plot_heatmap=False,
    base_duration=0.0,
    no_text=False,
    no_middle_point=False,
    no_radius_visual_angle=False,
):
    """
    CLI tool for scanpath visualization.

    Args:
        input: Input file path
        fixations: The fixations for plotting as string, e.g., "[(140, 131, 0.7031), (163, 151, 1.141)]". Fire automatically convert this string to tuple of values.
        output: Output file path (default: "default")
        plot_heatmap: If you want to plot heatmap as well (default: False)
        base_duration: Sometimes you will need a way to amplify the cycle, use this (default: 0.0)
        no_text: In case you don't want to see the text (default: False)
        no_middle_point: In case you don't want to plot the first point (default: False)
        no_radius_visual_angle: In case you want to plot with original radius (default: False)
    """

    # Access arguments - parse fixations string

    input_path = input
    output_path = output
    if output_path == "default":
        output_path = "./analysis/default_plot_coco_search/output_coco.jpg"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
    print(f"Input file: {input_path}")
    print(f"Output file: {output_path}")
    print(f"The fixations: {fixations}")

    # Create a simple namespace object to mimic args behavior for existing functions
    class Args:
        def __init__(self):
            self.base_duration = base_duration
            self.no_text = no_text
            self.no_middle_point = no_middle_point
            self.no_radius_visual_angle = no_radius_visual_angle

    args = Args()

    # Your main logic here
    process_files(input_path, output_path, fixations, args)
    if plot_heatmap:
        output_path = output_path.replace("output_coco", "output_coco_heatmap")
        process_files_heatmap(input_path, output_path, fixations, args)


def draw_style_coco_search(img, xs, ys, ts, args):
    print(xs)
    # Convert the image to RGB if it's in BGR format
    if len(img.shape) == 3 and img.shape[2] == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Draw arrows
    for i in range(1, len(xs)):
        cv2.arrowedLine(
            img,
            (xs[i - 1], ys[i - 1]),
            (xs[i], ys[i]),
            (255, 255, 0),
            2,
            tipLength=0.05,
        )

    # Draw circles and annotations
    for i in range(len(xs)):
        # two degree = 13*2
        rad = int(13 * 2 * (args.base_duration + ts[i]))
        if not args.no_radius_visual_angle:
            cv2.circle(
                img, (xs[i], ys[i]), rad, (254, 229, 152), -1
            )  # Yellow filled circle
            cv2.circle(img, (xs[i], ys[i]), rad, (255, 0, 0), 2)  # Red border circle
        else:
            cv2.circle(img, (xs[i], ys[i]), 13, (254, 229, 152), -1)
            cv2.circle(img, (xs[i], ys[i]), 13, (255, 0, 0), 2)
        if not args.no_text:
            text = str(i + 1)
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
            text_x = xs[i] - text_size[0] // 2
            text_y = ys[i] + text_size[1] // 2
            cv2.putText(
                img,
                text,
                (text_x, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 219, 132),
                2,
                cv2.LINE_AA,
            )

    # Convert the image back to BGR if needed
    if len(img.shape) == 3 and img.shape[2] == 3:
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

    return img


def process_files(input_path, output_path, fixations, args):
    # load ảnh dicom, và list fixations
    img = cv2.imread(input_path)
    img = cv2.resize(img, (512, 512))
    fixations = np.array(fixations)

    if args.no_middle_point:
        xs = fixations[:, 0].tolist()
        ys = fixations[:, 1].tolist()
        ts = fixations[:, 2]
    else:
        xs = [112] + fixations[:, 0].tolist()
        ys = [112] + fixations[:, 1].tolist()
        ts = fixations[:, 2]
        ts = np.insert(ts, 0, 0.5)
    xs = np.array(xs) / 224 * 512
    xs = xs.astype(int).tolist()
    ys = np.array(ys) / 224 * 512
    ys = ys.astype(int).tolist()
    # đi draw theo style
    img_drawn = draw_style_coco_search(img, xs, ys, ts, args)
    # save xuống
    cv2.imwrite(output_path, img_drawn)


def process_files_heatmap(input_path, output_path, fixations, args):
    fixations = np.array(fixations)
    if args.no_middle_point:
        xs = fixations[:, 0].tolist()
        ys = fixations[:, 1].tolist()
        ts = fixations[:, 2]
    else:
        xs = [112] + fixations[:, 0].tolist()
        ys = [112] + fixations[:, 1].tolist()
        ts = fixations[:, 2]
        ts = np.insert(ts, 0, 1)
    xs = np.array(xs).astype(int).tolist()
    ys = np.array(ys).astype(int).tolist()

    record = np.zeros([224, 224])
    np.add.at(record, (ys, xs), ts)
    fixation_map = record
    # apply gaussian uses ndimage.gaussian_filter
    # we will apply gaussian to the fixation map with radius = sigma computed for 224x224 for one degree of visual angle.
    heatmap = ndimage.gaussian_filter(fixation_map, sigma=26)
    heatmap = heatmap / heatmap.max()
    heatmap = (heatmap * 255).astype(np.uint8)

    heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    img = cv2.imread(input_path)
    img_resized = cv2.resize(img, (224, 224))

    # Merge the heatmap with the original image using alpha blending
    alpha = 0.3
    merged_img = cv2.addWeighted(img_resized, 1 - alpha, heatmap_color, alpha, 0)

    cv2.imwrite(output_path, merged_img)


if __name__ == "__main__":
    fire.Fire(main)
