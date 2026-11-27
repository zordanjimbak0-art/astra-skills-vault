---
name: gan-image-generation
description: "Generative Adversarial Networks (GAN) untuk sintesis gambar."
---

# Generative Adversarial Networks (GAN) & Visual Synthesis

Modul keahlian perancangan, pelatihan, dan inferensi arsitektur Generative Adversarial Networks (DCGAN, WGAN-GP, Pix2Pix, CycleGAN, ESRGAN) menggunakan PyTorch untuk sintesis citra, transfer gaya visual (*style transfer*), dan peningkatan resolusi super (*super-resolution*).

## Deskripsi
Keahlian ini mencakup arsitektur minimax generator-diskriminator terapan dalam domain visi komputer generatif. Mencakup stabilisasi pelatihan jaringan adverserial menggunakan Wasserstein Loss dengan Gradient Penalty (WGAN-GP), Spectral Normalization, Two Time-scale Update Rule (TTUR), arsitektur Residual-in-Residual Dense Block (RRDB) untuk super-resolution, perceptual loss berbasis feature map VGG19, serta strategi penanganan *mode collapse*.

## Kapan Menggunakan
- **Super-Resolution Tekstur Game:** Meningkatkan skala resolusi tekstur game lama (pixel art / tekstur 512px) ke resolusi 2K/4K tanpa blur menggunakan ESRGAN/Real-ESRGAN.
- **Sintesis Variasi Aset & Tekstur:** Menghasilkan variasi tak terbatas tekstur permukaan (tanah, dinding, bebatuan, sci-fi metallic plates) secara prosedural.
- **Image-to-Image & Domain Translation:** Mengubah citra siang menjadi malam, rendering sketsa konsep 2D menjadi tekstur realistis, atau transfer gaya visual antar domain lingkungan game.
- **Augmentasi Citra Sintetis:** Membuat sampel data gambar buatan realistis untuk memperkaya dataset deteksi objek yang langka.

## Prosedur Standar Eksekusi

### 1. Definisi Arsitektur Generator & Discriminator (PyTorch)
Bangun arsitektur konvolusi transpose (Upsampling) dan konvolusi berstriding:
```python
import torch
import torch.nn as nn

class Generator(nn.Module):
    def __init__(self, latent_dim=100, img_channels=3, feature_g=64):
        super().__init__()
        self.net = nn.Sequential(
            # Input: latent_dim x 1 x 1
            nn.ConvTranspose2d(latent_dim, feature_g * 8, 4, 1, 0, bias=False),
            nn.BatchNorm2d(feature_g * 8),
            nn.ReLU(True),
            # (feature_g * 8) x 4 x 4 -> (feature_g * 4) x 8 x 8
            nn.ConvTranspose2d(feature_g * 8, feature_g * 4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(feature_g * 4),
            nn.ReLU(True),
            # (feature_g * 4) x 8 x 8 -> (feature_g * 2) x 16 x 16
            nn.ConvTranspose2d(feature_g * 4, feature_g * 2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(feature_g * 2),
            nn.ReLU(True),
            # Output: img_channels x 64 x 64 dalam rentang [-1, 1]
            nn.ConvTranspose2d(feature_g * 2, img_channels, 4, 2, 1, bias=False),
            nn.Tanh()
        )

    def forward(self, z):
        return self.net(z)
```

### 2. Implementasi Gradient Penalty (WGAN-GP)
Stabilkan diskriminator/kritikus dengan penalti gradien untuk memenuhi kondisi 1-Lipschitz:
```python
def compute_gradient_penalty(critic, real_samples, fake_samples, device):
    alpha = torch.rand((real_samples.size(0), 1, 1, 1), device=device)
    interpolates = (alpha * real_samples + ((1 - alpha) * fake_samples)).requires_grad_(True)
    
    critic_interpolates = critic(interpolates)
    fake = torch.ones(critic_interpolates.shape, device=device, requires_grad=False)
    
    gradients = torch.autograd.grad(
        outputs=critic_interpolates,
        inputs=interpolates,
        grad_outputs=fake,
        create_graph=True,
        retain_graph=True,
        only_inputs=True,
    )[0]
    
    gradients = gradients.view(gradients.size(0), -1)
    gradient_penalty = ((gradients.norm(2, dim=1) - 1) ** 2).mean()
    return gradient_penalty
```

### 3. Perceptual Loss Berbasis VGG untuk Super-Resolution
Hitung jarak fitur mendalam alih-alih MSE piksel murni:
```python
import torchvision.models as models

class VGGLoss(nn.Module):
    def __init__(self, device="cuda"):
        super().__init__()
        vgg = models.vgg19(weights=models.VGG19_Weights.DEFAULT).features.eval().to(device)
        self.feature_extractor = nn.Sequential(*list(vgg.children())[:35]).eval()
        for param in self.feature_extractor.parameters():
            param.requires_grad = False
        self.criterion = nn.L1Loss()

    def forward(self, hr_generated, hr_target):
        feat_gen = self.feature_extractor(hr_generated)
        feat_target = self.feature_extractor(hr_target)
        return self.criterion(feat_gen, feat_target)
```

### 4. Pelatihan Bergantian (Alternating Minimax Optimization)
Jalankan loop optimasi terpisah untuk Critic/Discriminator dan Generator:
```python
# Rasio update: latih Critic 5 kali per 1 update Generator
n_critic = 5
lambda_gp = 10.0

for epoch in range(num_epochs):
    for batch_idx, (real_imgs, _) in enumerate(dataloader):
        real_imgs = real_imgs.to(device)
        batch_size = real_imgs.size(0)

        # --------------------- Train Critic ---------------------
        optimizer_c.zero_grad()
        z = torch.randn(batch_size, latent_dim, 1, 1, device=device)
        fake_imgs = netG(z).detach()

        loss_c_real = critic(real_imgs).mean()
        loss_c_fake = critic(fake_imgs).mean()
        gp = compute_gradient_penalty(critic, real_imgs, fake_imgs, device)

        loss_c = -(loss_c_real - loss_c_fake) + lambda_gp * gp
        loss_c.backward()
        optimizer_c.step()

        # --------------------- Train Generator -------------------
        if batch_idx % n_critic == 0:
            optimizer_g.zero_grad()
            gen_imgs = netG(z)
            loss_g = -critic(gen_imgs).mean()
            loss_g.backward()
            optimizer_g.step()
```

### 5. Checkpointing & EMA (Exponential Moving Average)
Pertahankan salinan bobot Generator yang dihaluskan (*smoothed EMA weights*) untuk hasil inferensi beresolusi tajam tanpa artefak visual:
```python
# Evaluasi visual menggunakan fixed noise tensor
with torch.no_grad():
    netG.eval()
    sample_outputs = netG(fixed_latent_vector)
    torchvision.utils.save_image(
        sample_outputs * 0.5 + 0.5, # Denormalisasi dari [-1, 1] ke [0, 1]
        f"samples/epoch_{epoch:03d}.png"
    )
```

## Best Practices
- **Normalisasi Input ke Rentang `[-1, 1]`:** Selalu gunakan aktivasi `Tanh` pada output akhir Generator dan pastikan normalisasi citra DataLoader bernilai `transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))`.
- **Gunakan WGAN-GP atau Hinge Loss:** Hindari vanilla minimax loss (`nn.BCELoss`) yang rawan mengalami *vanishing gradient* ketika Discriminator terlalu kuat dibandingkan Generator.
- **Terapkan Two Time-Scale Update Rule (TTUR):** Berikan learning rate yang sedikit berbeda (misal Critic `lr=4e-4`, Generator `lr=1e-4`) untuk mencegah ketidakseimbangan kapasitas konvergensi.
- **Manfaatkan Perceptual Loss:** Pada tugas Super-Resolution (ESRGAN), hindari penggunaan loss piksel murni (`L1`/`MSE`) sendirian karena akan menghasilkan citra buram (*oversmoothed*); kombinasikan dengan Perceptual Loss VGG dan Adversarial Loss.

## Referensi Tools
- **Pustaka Inti:** `torch`, `torchvision`, `torchaudio`
- **Arsitektur Generatif Teruji:** `diffusers`, `timm`, `lpips`
- **Super-Resolution Engine:** `Real-ESRGAN`, `BasicSR`
