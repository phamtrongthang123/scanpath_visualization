In this repo, I provide scripts to visualize scanpath with different styles.

This script will plot the fixations on the image for you. The format (color scheme and arrow and stuff) is from coco search.
For example:

```bash
uv run plot.py --input 0d1ee078-a0626f42-be615473-7bd0956b-c4ab11cc.jpg --fixations "[(140, 131, 0.7031), (163, 151, 1.141), (106, 124, 0.673), (102, 150, 0.749), (81, 170, 1.24)]"
```

This one scales the circle with duration to the visual angle.

## Example Output

<img src="0d1ee078-a0626f42-be615473-7bd0956b-c4ab11cc.jpg" width="224" height="224" alt="Input Image">
<img src="analysis/default_plot_coco_search/output_coco.jpg" width="224" height="224" alt="Output">
