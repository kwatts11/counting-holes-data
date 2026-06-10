# Ground Truth Hole Counts

This directory contains manually counted hole totals for evaluating counting accuracy.

## File Format

### filled_holes_counts.csv (Primary)
```csv
image_name,filled_holes
block_001.jpg,67
block_002.jpg,73
block_003.jpg,58
```

### full_counts.csv (Complete - if available)
```csv
image_name,empty_holes,filled_holes,total_holes
block_001.jpg,42,67,109
block_002.jpg,38,73,111
block_003.jpg,45,58,103
```

## Usage

### Evaluate filled hole counting (primary goal):
```bash
python scripts/count_evaluate.py \
    --model models/trained/best.pt \
    --test-images path/to/block/images \
    --ground-truth data/ground_truth/filled_holes_counts.csv
```

### Create template for your manual counts:
```bash
python scripts/count_evaluate.py \
    --model models/trained/best.pt \
    --test-images path/to/your/20/blocks \
    --create-template
```

## Notes
- **filled_holes** = holes containing mud/material (primary metric)
- **empty_holes** = clear black holes (secondary metric)
- **total_holes** = filled_holes + empty_holes (validation metric) 