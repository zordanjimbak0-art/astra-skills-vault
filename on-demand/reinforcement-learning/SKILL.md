---
name: reinforcement-learning
description: "Pembelajaran penguatan (RL) dengan Gymnasium/Stable-Baselines3."
---

# Reinforcement Learning (RL) & Game AI Agent

Modul keahlian pembelajaran penguatan (*Reinforcement Learning*) berbasis arsitektur standar Farama Gymnasium dan algoritma mutakhir Stable-Baselines3 (PPO, SAC, DQN, A2C) untuk pelatihan agen kecerdasan buatan otonom dalam simulasi game dan sistem kontrol adaptif.

## Deskripsi
Keahlian ini mencakup perancangan lingkungan (*environment design*) kustom sesuai API `gymnasium.Env`, rekayasa fungsi penghargaan (*reward shaping*), perumusan ruang aksi diskrit maupun kontinu (`Box`, `Discrete`, `MultiDiscrete`), vektorisasi lingkungan untuk pelatihan paralel multi-core (`SubprocVecEnv`), pemantauan kurva konvergensi via TensorBoard, serta evaluasi kestabilan kebijakan (*policy evaluation*) dan inferensi real-time.

## Kapan Menggunakan
- **AI Lawan & Pendamping Game:** Membangun agen bot game yang mampu belajar strategi adaptif menghadapi taktik pemain manusia secara dinamis.
- **Navigasi & Pathfinding Dinamis:** Melatih agen melewati rintangan dinamis tanpa navigasi peta statis (*heuristic navmesh bypass*).
- **Optimasi Kontrol & Parameter Simulas:** Mengatur throttle kendaraan virtual, keseimbangan robot bipedal, atau optimasi alokasi resource dalam game strategi.
- **Pencarian Solusi Heuristik Non-Linear:** Menyelesaikan teka-teki logika, penjadwalan kompleks, atau skenario minimax bertingkat tinggi.

## Prosedur Standar Eksekusi

### 1. Definisi Lingkungan Kustom (Custom Gymnasium Environment)
Bangun kelas lingkungan yang mengimplementasikan `reset()` dan `step()` standar:
```python
import gymnasium as gym
from gymnasium import spaces
import numpy as np

class CustomGameEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"]}

    def __init__(self):
        super().__init__()
        # Aksi: 0=Diam, 1=Maju, 2=Mundur, 3=Tembak
        self.action_space = spaces.Discrete(4)
        # Observasi: [jarak_musuh, hp_agent, amunisi, kecepatan]
        self.observation_space = spaces.Box(
            low=np.array([0.0, 0.0, 0.0, -10.0], dtype=np.float32),
            high=np.array([100.0, 100.0, 50.0, 10.0], dtype=np.float32),
            dtype=np.float32
        )
        self.state = None
        self.steps_taken = 0

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.state = np.array([50.0, 100.0, 25.0, 0.0], dtype=np.float32)
        self.steps_taken = 0
        info = {}
        return self.state, info

    def step(self, action):
        self.steps_taken += 1
        # Logika transisi state dan kalkulasi reward
        reward = -0.01 # Small time penalty to encourage speed
        if action == 3 and self.state[0] < 20.0 and self.state[2] > 0:
            reward += 10.0 # Reward tembakan tepat sasaran
            self.state[2] -= 1
        
        # Cek kondisi terminasi atau batas langkah
        terminated = bool(self.state[1] <= 0 or self.state[0] <= 0)
        truncated = bool(self.steps_taken >= 500)
        
        return self.state, reward, terminated, truncated, {}
```

### 2. Vektorisasi & Pra-Pemrosesan Lingkungan
Gunakan vektorisasi multi-environment untuk mempercepat pengumpulan pengalaman (*experience replay/rollouts*):
```python
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import VecNormalize, SubprocVecEnv

def make_env():
    return CustomGameEnv()

# Paralelisasi 8 proses lingkungan independen
vec_env = make_vec_env(make_env, n_envs=8, vec_env_cls=SubprocVecEnv)

# Normalisasi observasi dan reward agar gradien stabil
vec_env = VecNormalize(vec_env, norm_obs=True, norm_reward=True, clip_obs=10.0)
```

### 3. Konfigurasi Algoritma RL (PPO) & Callback
Gunakan algoritma Proximal Policy Optimization (PPO) dengan pemantauan TensorBoard:
```python
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback, EvalCallback

checkpoint_callback = CheckpointCallback(
    save_freq=25000,
    save_path="./logs/checkpoints/",
    name_prefix="rl_agent_ppo"
)

model = PPO(
    policy="MlpPolicy",
    env=vec_env,
    learning_rate=3e-4,
    n_steps=2048,
    batch_size=64,
    n_epochs=10,
    gamma=0.99,
    gae_lambda=0.95,
    clip_range=0.2,
    ent_coef=0.01, # Mendorong eksplorasi kebijakan
    verbose=1,
    tensorboard_log="./logs/tensorboard_rl/"
)

# Training agent selama 500.000 timesteps
model.learn(total_timesteps=500_000, callback=checkpoint_callback)
```

### 4. Evaluasi Kebijakan & Persistensi Model
Simpan bobot policy dan normalizer untuk deployment:
```python
# Simpan model dan statistik normalisasi
model.save("models/best_agent_ppo.zip")
vec_env.save("models/vec_normalize_stats.pkl")

# Pengujian inferensi otonom
loaded_model = PPO.load("models/best_agent_ppo.zip")
obs, _ = eval_env.reset()
done = False
while not done:
    action, _states = loaded_model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = eval_env.step(action)
    done = terminated or truncated
```

## Best Practices
- **Reward Shaping yang Teliti:** Hindari pemberian reward yang terlalu sering (*dense over-rewarding*) yang memicu *reward hacking*, di mana agen mencari jalan pintas untuk memaksimalkan angka tanpa menyelesaikan tujuan utama game.
- **Normalisasi Observasi & Reward:** Selalu bungkus lingkungan dengan `VecNormalize`. Perbedaan skala nilai sensor yang terlalu lebar (misal: koordinat [0-1000] vs kecepatan [-1, 1]) dapat merusak kestabilan jaringan saraf.
- **Atur Entropi untuk Eksplorasi Seimbang:** Nilai `ent_coef` (koefisien entropi) sebesar `0.005` hingga `0.02` pada PPO membantu mencegah agen terjebak di local optima terlalu dini.
- **Gunakan Deterministik Saat Produksi/Evaluasi:** Pastikan parameter `deterministic=True` dipanggil saat `model.predict()` di tahap evaluasi atau live game agar agen mengambil tindakan terbaik berdasarkan distribusi policy puncak.

## Referensi Tools
- **Framework Inti:** `gymnasium`, `stable-baselines3`, `torch`
- **Visualisasi & Logging:** `tensorboard`, `wandb`
- **Simulasi & Fisika:** `pygame`, `box2d-py`, `mujoco`
