# Raw Images

435 bee house block photos (`.jpg`) used for labeling, training, and evaluation.

## Naming

Numeric basenames (e.g. `1.jpg`, `100.jpg`, `113.jpg`). Annotation and ground-truth files use the same basename with different extensions.

## Subsets in main project

| Subset | Typical use |
|--------|-------------|
| Blocks with `annotations/*.txt` | YOLO training |
| Blocks listed in `ground-truth/filled_holes_counts.csv` | Counting evaluation |

Not every image has both annotations and ground-truth counts.
