Models directory

This folder is intended to hold model checkpoints used by the application.

DO NOT commit large binary model files to GitHub. Instead, place checkpoints here locally and add them to `.gitignore`.

Expected files (not included):
- `yolov5_best.pt` (or link to `yolov5/runs/train/exp5/weights/best.pt`)
- `vit_h.pth` (SAM checkpoint)

To download or place models:
1. Create the directory `models/` at the project root.
2. Place model files inside `models/`.
3. Update `flask/app.py` if you change the expected path.
