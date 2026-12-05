"""Downloads the two OpenCV Zoo face models (~37 MB total, Apache-2.0) into ./models. Run once: python download_models.py"""
import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

DEST = Path(__file__).parent / "models"
FILES = {
    "face_detection_yunet_2023mar.onnx": ("https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx", 150_000),
    "face_recognition_sface_2021dec.onnx": ("https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec.onnx", 30_000_000),
}
KNOWN_SHA256 = {   # published by a third-party mirror; a mismatch only warns
    "face_detection_yunet_2023mar.onnx": "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
    "face_recognition_sface_2021dec.onnx": "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79",
}
DEST.mkdir(exist_ok=True)
ok = True
for name, (url, min_size) in FILES.items():
    path = DEST / name
    if path.exists() and path.stat().st_size >= min_size:
        print("already have", name); continue
    print("downloading", name, "...")
    try:
        urllib.request.urlretrieve(url, path)
    except Exception as e:
        print("  FAILED:", e); ok = False; continue
    size = path.stat().st_size
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"  {size:,} bytes, sha256 {digest[:16]}...")
    if size < min_size:
        print("  file looks too small (maybe an error page). Delete it and download manually."); ok = False
    elif digest != KNOWN_SHA256[name]:
        print("  WARNING: sha256 differs from the expected value. It may still work, but check the source.")
if not ok:
    print("\nManual download: open huggingface.co/opencv/face_detection_yunet and huggingface.co/opencv/face_recognition_sface,"
          "\nclick 'Files', download the two .onnx files above and put them in the models/ folder.")
    sys.exit(1)
web = Path(__file__).parent / "webapp" / "models"       # the Mini App runs the SFace model on the phone: it needs a copy on your web host
web.mkdir(parents=True, exist_ok=True)
shutil.copy(DEST / "face_recognition_sface_2021dec.onnx", web / "face_recognition_sface_2021dec.onnx")
print("Models ready in", DEST, "and (for the Mini App)", web, "- redeploy the whole webapp/ folder to Netlify")
