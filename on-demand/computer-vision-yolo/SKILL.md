---
name: computer-vision-yolo
description: "Deteksi objek real-time menggunakan YOLOv8/YOLOv9."
---

# Real-Time Computer Vision YOLO (v8 / v9)

Modul keahlian deteksi objek (*object detection*), segmentasi instans (*instance segmentation*), pelacakan multi-objek (*multi-object tracking*), dan inferensi berkecepatan tinggi menggunakan Ultralytics YOLOv8/YOLOv9 serta akselerasi ONNX Runtime GPU.

## Deskripsi
Keahlian ini mencakup perancangan alur kerja computer vision modern dari persiapan dataset teranotasi, data augmentation, transfer learning / fine-tuning arsitektur YOLO (You Only Look Once), validasi performa model (mAP50, mAP50-95), hingga ekspor dan kuantisasi model ke format ONNX dan TensorRT untuk inferensi latensi rendah pada GPU maupun edge-device.

## Kapan Menggunakan
- **Deteksi Objek Real-Time:** Mengenali entitas game, musuh, item, rintangan visual, atau elemen UI antarmuka secara instan dari tangkapan layar/kamera.
- **Automasi Bot & Visi Game:** Menentukan koordinat bounding box sasaran untuk navigasi otonom atau bot pengujian game.
- **Inspeksi Visual & Pengawasan:** Mendeteksi anomali pada video stream, perhitungan jumlah objek bergerak, atau pengawasan keamanan area.
- **Inferensi Model Ringan di Produksi:** Menjalankan model penglihatan komputer dengan latensi di bawah 10-15 ms per frame menggunakan akselerasi ONNX Runtime CUDA/DirectML.

## Prosedur Standar Eksekusi

### 1. Strukturisasi Dataset Format YOLO
Susun dataset gambar dan label dengan format normalisasi bounding box: `<class_id> <x_center> <y_center> <width> <height>` (rentang nilai 0.0 sampai 1.0).
Buat file definisi data `dataset.yaml`:
```yaml
path: c:/Users/USER/Documents/Game/datasets/target_detector
train: images/train
val: images/val
test: images/test

names:
  0: enemy_unit
  1: vehicle
  2: collectible_item
```

### 2. Pelatihan & Fine-Tuning Model (PyTorch / Ultralytics)
Latih model kustom menggunakan pretrained backbone (misal: `yolov8s.pt` atau `yolov9c.pt`):
```python
from ultralytics import YOLO

# Muat arsitektur pretrained untuk transfer learning
model = YOLO("yolov8s.pt")

# Jalankan training loop dengan konfigurasi optimal
results = model.train(
    data="dataset.yaml",
    epochs=80,
    imgsz=640,
    batch=16,
    device=0,          # GPU CUDA index 0
    workers=4,
    optimizer="AdamW",
    lr0=0.001,
    lrf=0.01,
    patience=15,       # Early stopping
    save=True,
    project="runs/detect",
    name="custom_detector_v1"
)
```

### 3. Validasi & Evaluasi Metrik
Periksa akurasi mAP pada test set:
```python
metrics = model.val(data="dataset.yaml", split="test")
print("mAP50-95:", metrics.box.map)
print("mAP50:", metrics.box.map50)
print("Precision:", metrics.box.mp)
print("Recall:", metrics.box.mr)
```

### 4. Ekspor Model ke ONNX untuk Produksi
Konversikan model PyTorch menjadi format terbuka ONNX dengan optimasi FP16 dan dynamic axes jika diperlukan:
```python
# Ekspor dengan optimasi FP16 untuk akselerasi Tensor Core
exported_path = model.export(
    format="onnx",
    imgsz=640,
    half=True,         # FP16 precision
    dynamic=False,     # Static shape untuk performa maksimal pada fixed resolution
    opset=17
)
print("Model diekspor ke:", exported_path)
```

### 5. Inferensi Real-Time Menggunakan ONNX Runtime & OpenCV
Jalankan loop inferensi berkecepatan tinggi tanpa dependensi PyTorch:
```python
import cv2
import numpy as np
import onnxruntime as ort

# Inisialisasi ONNX Runtime InferenceSession dengan CUDA Execution Provider
session = ort.InferenceSession(
    "runs/detect/custom_detector_v1/weights/best.onnx",
    providers=["CUDAExecutionProvider", "CPUExecutionProvider"]
)
input_name = session.get_inputs()[0].name

# Tangkap frame video
cap = cv2.VideoCapture(0)
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Preprocessing: resize ke 640x640, konversi BGR ke RGB, normalisasi [0, 1]
    input_img = cv2.resize(frame, (640, 640))
    input_img = cv2.cvtColor(input_img, cv2.COLOR_BGR2RGB)
    input_tensor = input_img.astype(np.float16) / 255.0
    input_tensor = np.transpose(input_tensor, (2, 0, 1)) # HWC ke CHW
    input_tensor = np.expand_dims(input_tensor, axis=0)  # Batch dimension (1, 3, 640, 640)

    # Inferensi
    outputs = session.run(None, {input_name: input_tensor})
    # Lakukan Post-processing (NMS, scale box koordinat kembali ke dimensi asli frame)
    # Tampilkan hasil deteksi dengan cv2.rectangle
    cv2.imshow("Detection Feed", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

## Best Practices
- **Kualitas & Variasi Anotasi:** Pastikan bounding box menempel rapat pada objek tanpa margin kosong berlebih, dan sertakan latar belakang negatif (*background images*) tanpa anotasi sebesar 5-10% untuk meminimalkan false positive.
- **Pilih Ukuran Backbone yang Proporsional:** Gunakan model Nano (`yolov8n`) atau Small (`yolov8s`) untuk inferensi real-time CPU/DirectML ber-FPS tinggi; gunakan model Medium (`yolov8m`) atau YOLOv9c hanya jika dibutuhkan presisi tinggi untuk objek kecil.
- **Kuantisasi FP16 / INT8:** Pada GPU modern bertipe NVIDIA Tensor Core atau AMD RDNA, inferensi model format FP16 memotong konsumsi VRAM hingga separuh dan melipatgandakan throughput FPS tanpa degradasi mAP yang berarti.
- **Tuning NMS (Non-Maximum Suppression):** Sesuaikan nilai confidence threshold (`conf=0.35`) dan IoU threshold (`iou=0.45`) untuk menyeimbangkan antara deteksi ganda dan deteksi terlewat.

## Referensi Tools
- **Framework Inti:** `ultralytics`, `torch`, `torchvision`
- **Engine Inferensi:** `onnxruntime-gpu`, `tensorrt`, `openvino`
- **Anotasi & Preprocessing:** `opencv-python`, `supervision`, `roboflow`
