Archive of removed/relocated items

The following folders were moved into this `archive/` directory to keep the repository clean while preserving data:

- `past/` : historical image copies
- `segment-anything/assets/` : demo assets
- `segment-anything/demo/` : demo web app and frontend
- `segment-anything/notebooks/` : example notebooks
- `segment-anything/segment_anything.egg-info/` : packaging metadata

If you need any of these files later, restore them from `archive/`.

To permanently remove these files from the repository, run `git rm -r --cached archive/` then commit and optionally delete the `archive/` directory from disk.
