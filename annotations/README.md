# Annotations

YOLO-format label files for bee house hole detection.

## Format

One `.txt` file per annotated image. Each line:

```
class_id x_center y_center width height
```

- Class `0` = empty hole  
- Class `1` = filled hole  
- Coordinates normalized 0.0–1.0  

See `../how-annotations-work/README.md` for full specification and workflow.

## Files

Each file pairs with the same-named image in `../images/` (e.g. `100.txt` ↔ `100.jpg`).
