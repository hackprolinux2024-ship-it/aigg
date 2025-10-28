import cv2
import os
from pathlib import Path

# Test simple detection
image_path = "media/temp/test.jpg"  # We'll use this path later
cascades_dir = cv2.data.haarcascades
face_cascade = cv2.CascadeClassifier(os.path.join(cascades_dir, 'haarcascade_frontalface_default.xml'))

if os.path.exists(image_path):
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    print(f"Found {len(faces)} faces")
    print(f"Cascades directory: {cascades_dir}")
else:
    print("Test image not found. Create one in media/temp/test.jpg")
print("OpenCV cascade path:", cv2.data.haarcascades)
