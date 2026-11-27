---
name: godot-gdscript-game-dev
description: "Pengembangan game lengkap menggunakan Godot Engine 4 (GDScript 2.0), struktur node tree, signals, CharacterBody2D/3D physics, AnimationPlayer/Tree, dan ekspor ringan mandiri."
---

# Godot Engine 4 & GDScript Game Development

Skill ini memandu pembuatan game dari nol menggunakan Godot Engine 4 dengan bahasa GDScript 2.0 yang modern, bertipe statis (*Static Typing*), arsitektur Node & Signal yang bersih, serta optimalisasi performa tinggi untuk game 2D dan 3D.

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Mengembangkan game indie 2D atau 3D mandiri yang sangat ringan, tanpa bloatware, dan bebas biaya royalti.
- Membangun kontrol karakter halus dengan `CharacterBody2D` atau `CharacterBody3D` (`move_and_slide`).
- Mengatur komunikasi decoupled antar komponen game menggunakan sistem sinyal kustom (*Observer Pattern*).
- Menghubungkan animasi karakter halus dengan `AnimationTree` (State Machine / BlendSpace2D).
- Menghasilkan build executable `.exe` mandiri berukuran sangat kecil (< 50MB) yang berjalan secepat kilat pada PC Komandan.

---

## 2. Pola Arsitektur Node & Sinyal Godot 4

### A. Hirarki Scene Standar Karakter 3D
```text
Player (CharacterBody3D)
├── CollisionShape3D (Kapsul Fisika)
├── MeshInstance3D (Model 3D Karakter)
├── CameraPivot (Node3D)
│   └── SpringArm3D (Pencegah tembus dinding)
│       └── Camera3D
└── AnimationPlayer & AnimationTree
```

### B. Komunikasi Decoupled via Signals
Aturan emas Godot: *"Call down, Signal up"*.
- Node induk boleh memanggil fungsi node anak secara langsung.
- Node anak dilarang keras memanggil fungsi node induk secara eksplisit; anak hanya memancarkan (*emit*) sinyal, dan induk mendengarkannya (*connect*).

---

## 3. Implementasi Kode Nyata (GDScript 2.0 Statis)

```gdscript
# PlayerShip3D.gd - Godot 4 Starfighter Controller
class_name PlayerShip3D
extends CharacterBody3D

signal health_changed(new_health: float, max_health: float)
signal weapon_fired(projectile_pos: Vector3, direction: Vector3)

@export_group("Flight Dynamics")
@export var max_speed: float = 45.0
@export var acceleration: float = 28.0
@export var roll_speed: float = 3.5
@export var pitch_speed: float = 2.8

@export_group("Combat Stats")
@export var max_health: float = 100.0
var current_health: float

@onready var left_cannon: Marker3D = $LeftCannonMarker
@onready var right_cannon: Marker3D = $RightCannonMarker

var shoot_cooldown: float = 0.0
const FIRE_RATE: float = 0.12 # Detik antar tembakan

func _ready() -> void:
    current_health = max_health
    emit_signal("health_changed", current_health, max_health)

func _physics_process(delta: float) -> void:
    # 1. Input Manuver (Kompatibel 60% Keyboard - WASD & Panah)
    var input_pitch: float = Input.get_axis("ui_up", "ui_down") # W / S
    var input_roll: float = Input.get_axis("ui_right", "ui_left") # D / A
    var input_thrust: float = 1.0 # Kecepatan jelajah konstan maju

    # 2. Rotasi Aerodinamis Halus
    rotation.x = lerp_angle(rotation.x, input_pitch * 0.45, pitch_speed * delta)
    rotation.z = lerp_angle(rotation.z, input_roll * 0.65, roll_speed * delta)

    # 3. Kalkulasi Vektor Kecepatan
    var forward_dir: Vector3 = -transform.basis.z
    velocity = velocity.move_toward(forward_dir * max_speed, acceleration * delta)

    move_and_slide()

    # 4. Sistem Tembakan
    if shoot_cooldown > 0.0:
        shoot_cooldown -= delta

    if Input.is_action_pressed("fire_laser") and shoot_cooldown <= 0.0:
        _fire_weapons()

func _fire_weapons() -> void:
    shoot_cooldown = FIRE_RATE
    # Pancarkan sinyal tembak dari kedua moncong meriam sayap
    emit_signal("weapon_fired", left_cannon.global_position, -global_transform.basis.z)
    emit_signal("weapon_fired", right_cannon.global_position, -global_transform.basis.z)

func take_damage(amount: float) -> void:
    current_health = maxf(0.0, current_health - amount)
    emit_signal("health_changed", current_health, max_health)
    if current_health <= 0.0:
        _destroy_ship()

func _destroy_ship() -> void:
    # Picu ledakan dan restart scene
    queue_free()
```

---

## 4. Panduan Optimasi Workstation Komandan (Ryzen 5 5600 + RX 580)
- **Renderer Selection Godot 4:**
  - Pilih **Compatibility Renderer (OpenGL 3 / WebGL)** untuk performa frame-rate ekstrem (200+ FPS) dengan memori VRAM sangat irit (< 300MB).
  - Jika menginginkan refleksi SSR dan Volumetric Fog, pilih **Forward+ (Vulkan)** dengan menyetel *Shadow Resolution* ke 2048 dan *MSAA* ke 2x agar Radeon RX 580 4GB berjalan tenang di bawah 65°C.
