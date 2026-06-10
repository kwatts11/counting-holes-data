# How Annotations Work

Bee house hole detection uses **YOLO object-detection labels**: one `.txt` file per image, one line per hole.

## Classes

| Class ID | Meaning |
|----------|---------|
| `0` | Empty hole (clear opening) |
| `1` | Filled hole (mud, nest material, or occlusion) |

## File naming

Each annotation file must match its image basename:

```
images/100.jpg  →  annotations/100.txt
images/10.jpg   →  annotations/10.txt
```

Only images with a matching `.txt` file are used for YOLO training.

## YOLO line format

Each line in a `.txt` file:

```
class_id x_center y_center width height
```

All coordinates are **normalized to 0.0–1.0** relative to image width and height.

Example (`annotations/100.txt`):

```
0 0.092143 0.157143 0.050000 0.050000
1 0.120000 0.154286 0.050000 0.050000
1 0.143571 0.145714 0.050000 0.050000
```

- `x_center`, `y_center`: hole center
- `width`, `height`: bounding box size (often ~0.05 for circular holes)

## Coordinate system

```
(0,0) ───────────── (1,0)
  │                   │
  │     (0.5, 0.5)    │   image center
  │                   │
(0,1) ───────────── (1,1)
```

Pixel to normalized conversion:

```python
x_center = pixel_x / image_width
y_center = pixel_y / image_height
width    = box_width / image_width
height   = box_height / image_height
```

## Annotation workflow

1. Load images in `annotation-software/hole_annotator.py`.
2. Click each hole; toggle **filled** vs **empty** mode.
3. Right-click to remove a misplaced mark.
4. Export YOLO files to `annotations/`.
5. Confirm each exported basename matches an image in `images/`.

## Ground truth vs bounding boxes

| Asset | Purpose | Location |
|-------|---------|----------|
| YOLO `.txt` files | Train detector (where each hole is) | `annotations/` |
| `filled_holes_counts.csv` | Evaluate counting accuracy (totals only) | `ground-truth/` |

Ground truth counts do **not** replace YOLO labels for training. They are used to score how well the trained model counts filled holes on held-out blocks.

## Quality checklist

- One `.txt` per labeled image; names match exactly
- Only class `0` or `1`
- All values between 0.0 and 1.0
- Both classes present across the dataset when possible
- No empty annotation files for images you intend to train on

## Current dataset snapshot

- **435** images in `images/`
- **9** annotated blocks in `annotations/` (expand by labeling more images)
- Manual filled-hole counts for evaluation blocks in `ground-truth/filled_holes_counts.csv`
