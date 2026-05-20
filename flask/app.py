import os
import sys
from pathlib import Path
import cv2
import numpy as np
import torch
from flask import Flask, request, render_template, redirect, url_for, send_from_directory
import csv
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
YOLOV5_DIR = ROOT_DIR / "yolov5"

sys.path.append(str(YOLOV5_DIR))

from models.common import DetectMultiBackend
from segment_anything import SamPredictor, sam_model_registry

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = BASE_DIR / "uploads"
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "tiff"}

app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

weights_path = ROOT_DIR / "yolov5" / "runs" / "train" / "exp5" / "weights" / "best.pt"
device = "cpu"
model = DetectMultiBackend(weights_path, device=device)

sam_checkpoint = ROOT_DIR / "segment-anything" / "vit_h.pth"
sam = sam_model_registry["vit_h"](checkpoint=sam_checkpoint)
sam_predictor = SamPredictor(sam)

output_csv = BASE_DIR / "detection_results.csv"
if not output_csv.exists():
    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Image", "ComponentArea", "ImageArea", "VoidPercentage", "Confidence", "AnnotatedImage"] )


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def process_image(image_path):
    img = cv2.imread(str(image_path))
    if img is None:
        raise FileNotFoundError(f"Image not found or unsupported: {image_path}")

    h, w, _ = img.shape
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    sam_predictor.set_image(img_rgb)
    # Simple automatic prompts — replace with interactive input if needed
    input_point = np.array([[100, 100], [200, 200]])
    input_label = np.array([1, 0])
    masks, scores, logits = sam_predictor.predict(
        point_coords=input_point,
        point_labels=input_label,
        multimask_output=True,
    )

    mask = masks[0].astype(bool)
    component_area = int(np.sum(mask))
    image_area = int(h * w)
    void_area = image_area - component_area
    void_percentage = (void_area / image_area) * 100 if image_area else 0.0
    confidence = float(scores[0]) * 100 if len(scores) else 0.0

    # Annotated overlay
    annotated = img.copy()
    color_layer = np.zeros_like(annotated)
    color_layer[mask] = (0, 0, 255)
    annotated = cv2.addWeighted(annotated, 1.0, color_layer, 0.5, 0)

    mask_uint8 = (mask.astype('uint8') * 255)
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(annotated, contours, -1, (0, 255, 0), 2)

    cv2.putText(annotated, f"Void%: {void_percentage:.1f}%", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
    cv2.putText(annotated, f"Conf: {confidence:.1f}%", (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

    return img, mask, annotated, component_area, image_area, void_percentage, confidence


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("image")
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            image_path = app.config["UPLOAD_FOLDER"] / filename
            file.save(str(image_path))

            # process image and write annotated file
            _, mask, annotated_img, component_area, image_area, void_percent, confidence = process_image(image_path)

            annotated_name = f"annotated_{filename}"
            annotated_path = app.config["UPLOAD_FOLDER"] / annotated_name
            cv2.imwrite(str(annotated_path), annotated_img)

            with open(output_csv, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([filename, component_area, image_area, f"{void_percent:.2f}%", f"{confidence:.2f}%", annotated_name])

            return redirect(url_for("results", image=filename))

    return render_template("index.html")


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/results")
def results():
    image = request.args.get("image")
    data = []

    if output_csv.exists():
        with open(output_csv, "r", newline="") as f:
            reader = csv.DictReader(f)
            data = list(reader)

    image_url = url_for("uploaded_file", filename=image) if image else None
    return render_template("results.html", data=data, image=image, image_url=image_url)


@app.route('/download_csv')
def download_csv():
    if output_csv.exists():
        return send_from_directory(BASE_DIR, output_csv.name, as_attachment=True)
    return "CSV not found", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
