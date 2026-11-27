---
name: texture-upscaling-ai
description: "Upscaling tekstur game menggunakan AI (ESRGAN, Real-ESRGAN)."
---

# Texture Upscaling AI

## Deskripsi
Skill untuk meningkatkan resolusi tekstur game menggunakan model AI super-resolution. Sangat berguna untuk meremasterkan tekstur game lawas dari 256x256 ke 1024x1024 atau lebih tinggi tanpa kehilangan detail.

## Kapan Menggunakan
- Meremasterkan tekstur game retro/lawas ke resolusi tinggi
- Membuat HD texture pack untuk komunitas modding
- Upscale screenshot atau sprite 2D game pixel art
- Batch processing ratusan tekstur sekaligus

## Prosedur

### 1. Model AI untuk Upscaling
| Model | Kelebihan | Cocok Untuk |
|-------|-----------|-------------|
| Real-ESRGAN | General purpose, hasil natural | Foto, tekstur realistis |
| ESRGAN 4x+ | Detail tajam | Tekstur game 3D |
| Real-CUGAN | Preservasi garis dan warna | Anime, sprite 2D |
| SwinIR | State-of-the-art quality | Tekstur high-end |
| Waifu2x | Ringan, cepat | Pixel art, manga, sprites |

### 2. Instalasi Real-ESRGAN (CLI)
```bash
# Clone repository
git clone https://github.com/xinntao/Real-ESRGAN.git
cd Real-ESRGAN
pip install -r requirements.txt
python setup.py develop

# Download pre-trained model
wget https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth -P weights/
```

### 3. Upscale Single Texture
```bash
python inference_realesrgan.py -n RealESRGAN_x4plus -i input.png -o output.png -s 4
# -s 4 = upscale 4x (256x256 -> 1024x1024)
```

### 4. Batch Processing
```bash
# Upscale semua file di folder
python inference_realesrgan.py -n RealESRGAN_x4plus -i ./textures_lowres/ -o ./textures_hires/ -s 4 --suffix _4x

# Dengan format output tertentu
python inference_realesrgan.py -n RealESRGAN_x4plus -i ./input/ -o ./output/ -s 4 --ext png
```

### 5. Portable Version (tanpa Python)
```bash
# Download Real-ESRGAN portable (Windows)
# realesrgan-ncnn-vulkan (mendukung GPU AMD RX 580 via Vulkan)
realesrgan-ncnn-vulkan.exe -i input.png -o output.png -n realesrgan-x4plus -s 4
```

### 6. Script Batch untuk Folder Tekstur
```python
import os
import subprocess

input_dir = r"D:\Game\texture_lowres"
output_dir = r"D:\Game\texture_hires"
os.makedirs(output_dir, exist_ok=True)

esrgan_exe = r"D:\Tools\realesrgan-ncnn-vulkan.exe"

for f in os.listdir(input_dir):
    if f.lower().endswith(('.png', '.jpg', '.bmp', '.tga')):
        inp = os.path.join(input_dir, f)
        out = os.path.join(output_dir, f)
        subprocess.run([esrgan_exe, "-i", inp, "-o", out, "-n", "realesrgan-x4plus", "-s", "4"])
        print(f"Upscaled: {f}")
```

## Best Practices
- Gunakan `realesrgan-ncnn-vulkan` untuk akselerasi GPU AMD (Vulkan)
- Untuk tekstur game, upscale 2x atau 4x (lebih dari itu bisa menghasilkan artefak)
- Konversi TGA/DDS ke PNG sebelum upscale, lalu konversi kembali setelahnya
- Perhatikan normal map — jangan upscale dengan model yang sama, gunakan model khusus
- Bandingkan hasil dengan tekstur asli di game sebelum distribusi
- Kompres tekstur hasil ke DDS (BC7/DXT5) untuk menjaga performa game

## Referensi Tools
- **Real-ESRGAN ncnn Vulkan**: Upscaler portable mendukung GPU AMD
- **Cupscale**: GUI frontend untuk ESRGAN di Windows
- **chaiNNer**: Node-based image processing dengan AI upscaling
- **Waifu2x-caffe**: Upscaler ringan untuk sprite dan artwork
- **NVIDIA Texture Tools**: Konversi DDS setelah upscaling
- **texconv**: Microsoft tool untuk konversi format tekstur DirectX
