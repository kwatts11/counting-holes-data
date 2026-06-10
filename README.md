# Raw Data

Self-contained bee house hole dataset: images, YOLO annotations, manual counts, documentation, and annotation tooling.

## Folder layout

| Folder | Contents |
|--------|----------|
| `images/` | 435 raw bee house block photos (`.jpg`) |
| `annotations/` | YOLO `.txt` labels (one file per annotated image) |
| `how-annotations-work/` | Format spec, classes, workflow, validation |
| `ground-truth/` | Manual filled-hole counts for evaluation |
| `annotation-software/` | Desktop tool for labeling holes |

## Quick start

1. Open images from `images/`.
2. Label holes with `annotation-software/hole_annotator.py` (see that folder’s README).
3. Export YOLO `.txt` files into `annotations/` (basename must match image, e.g. `100.jpg` → `100.txt`).
4. Add or verify manual counts in `ground-truth/filled_holes_counts.csv`.

## Relationship to main project

The training pipeline under `data/` uses the same formats. Files here are a copy of the raw assets for sharing, backup, or offline labeling. After updating annotations here, sync matching files to `data/annotations/` and images to `data/training_blocks/` as needed.
