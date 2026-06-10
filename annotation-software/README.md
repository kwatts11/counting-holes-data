# Hole Annotation Software

Desktop GUI for marking empty and filled holes on bee house images and exporting YOLO labels.

## Requirements

```bash
pip install pillow opencv-python numpy pandas
```

(`tkinter` is included with most Python installs on Windows.)

## Run

From this directory:

```bash
python hole_annotator.py
```

Or from project root:

```bash
python raw-data/annotation-software/hole_annotator.py
```

## Usage

1. **Load Images** — select folder (use `../images/` or a subset).
2. **Mode** — switch between **Filled** and **Empty** before clicking holes.
3. **Left-click** — add hole at cursor.
4. **Right-click** — remove nearest hole.
5. **Export Annotations** — choose output folder (use `../annotations/`).

Progress auto-saves to `annotation_progress.json` in the working directory.

## Export output

- One `.txt` per annotated image (YOLO format)
- `classes.txt` — class names (`empty`, `filled`)
- `annotation_summary.txt` — export statistics

Default box size in export is 5% of image width/height; adjust in code if holes need tighter boxes.
