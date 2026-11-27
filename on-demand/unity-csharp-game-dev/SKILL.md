---
name: unity-csharp-game-dev
description: "Pengembangan game Unity C# dari nol, physics system."
---

# 🎮 Unity C# Game Engineering & Multi-Platform Systems

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas arsitektur pemrograman game menggunakan engine Unity dan bahasa C#, mencakup siklus hidup MonoBehaviour, simulasi fisika (Physics 2D/3D), sistem animasi Mecanim, perancangan antarmuka UI Canvas responsif, serta optimasi build multi-platform.

## ## Deskripsi
Unity adalah salah satu engine pengembangan game paling populer di dunia yang mendukung pembuatan game 2D, 3D, VR, dan AR untuk PC, konsol, mobile, dan web. Keahlian ini mencakup perancangan pola arsitektur kode C# yang bersih (ScriptableObject-based architecture, Event Bus, Object Pooling), integrasi simulasi fisika presisi tanpa stutter, pengendalian state machine animasi, pengaturan hierarki UI Canvas teroptimasi, serta manajemen pipeline kompilasi IL2CPP untuk berbagai target platform.

## ## Kapan Menggunakan
- Memulai proyek game baru dari nol dengan fondasi sistem dan arsitektur kode yang scalable.
- Mengimplementasikan mekanika pergerakan karakter (character controller, rigidbody movement, raycast ground detection).
- Menghubungkan parameter animasi dengan state machine Mecanim (Blend Trees, transitions, sub-state machines).
- Merancang antarmuka game (HUD, menu, inventory, dialog) menggunakan Canvas, TextMeshPro, dan UI Toolkit.
- Melakukan profiling performa game (profiler CPU, GC allocation, GPU render thread, draw calls/batches, texture compression).
- Mengonfigurasi build pipelines untuk Windows, Android (AAB), iOS, WebGL, atau Linux.

## ## Prosedur

### 1. Arsitektur Proyek & Pola Pemrograman C#
- Struktur folder standar Unity:
  - `Assets/_Project/Scripts/` (Core, Player, Enemies, UI, Managers)
  - `Assets/_Project/Prefabs/`
  - `Assets/_Project/ScriptableObjects/` (Game Events, Channels, Data Configs)
  - `Assets/_Project/Art/` (Textures, Models, Materials, Animations)
  - `Assets/_Project/Audio/`
- Terapkan pemisahan logika dari ketergantungan MonoBehaviour langsung menggunakan **ScriptableObjects** untuk data driven design dan decoupled event channels:
  ```csharp
  [CreateAssetMenu(fileName = "GameEvent", menuName = "Events/Game Event")]
  public class GameEvent : ScriptableObject
  {
      private readonly List<GameEventListener> listeners = new List<GameEventListener>();

      public void Raise()
      {
          for (int i = listeners.Count - 1; i >= 0; i--)
              listeners[i].OnEventRaised();
      }

      public void RegisterListener(GameEventListener listener) => listeners.Add(listener);
      public void UnregisterListener(GameEventListener listener) => listeners.Remove(listener);
  }
  ```

### 2. Implementasi Sistem Fisika (Physics 2D / 3D)
- Gunakan `FixedUpdate()` untuk semua modifikasi berbasis gaya fisik (`Rigidbody.AddForce`, `Rigidbody.MovePosition`):
  ```csharp
  [RequireComponent(typeof(Rigidbody))]
  public class PlayerMovement : MonoBehaviour
  {
      [SerializeField] private float moveSpeed = 8f;
      private Rigidbody rb;
      private Vector3 inputVector;

      private void Awake() => rb = GetComponent<Rigidbody>();
      private void Update() => inputVector = new Vector3(Input.GetAxisRaw("Horizontal"), 0f, Input.GetAxisRaw("Vertical")).normalized;
      private void FixedUpdate() => rb.MovePosition(rb.position + inputVector * (moveSpeed * Time.fixedDeltaTime));
  }
  ```
- Optimasi Layer Collision Matrix di Project Settings -> Physics untuk mematikan pengecekan tabrakan layer yang tidak relevan.
- Gunakan Raycast NonAlloc (`Physics.RaycastNonAlloc`) untuk menghindari alokasi memori sampah (Garbage Collection spikes) di setiap frame.

### 3. Sistem Animasi Mecanim
- Buat Animator Controller dengan struktur state machine hierarkis:
  - Terapkan **Blend Trees** (1D/2D) untuk transisi halus antara Idle, Walk, Run, dan Sprint berdasarkan parameter float.
  - Gunakan trigger atau boolean untuk aksi transien (Jump, Attack, Hurt).
  - Manfaatkan `StateMachineBehaviour` pada state animasi untuk mengeksekusi logika saat memasuki atau meninggalkan state (misal: aktifkan hitbox pedang).

### 4. UI Canvas & Responsive Layout
- Pisahkan Canvas menjadi beberapa layer independen:
  - Canvas Statis (background, border, label statis yang jarang berubah).
  - Canvas Dinamis (HUD nyawa, mini-map, timer angka yang sering diperbarui setiap frame).
  *Alasan:* Perubahan pada satu elemen Canvas memicu recalculation mesh untuk seluruh elemen di Canvas yang sama.
- Selalu gunakan TextMeshPro (TMP) untuk rendering teks tajam dengan SDF shader.
- Konfigurasi `Canvas Scaler` ke mode `Scale With Screen Size` (resolusi referensi misal 1920x1080).

### 5. Optimasi & Multi-Platform Build
- **Object Pooling:** Buat sistem pool untuk proyektil, efek partikel, dan musuh agar terhindar dari `Instantiate()` dan `Destroy()` runtime yang mahal.
- **Occlusion Culling & LOD:** Siapkan Mesh Level of Detail (LOD) dan bake Occlusion Culling untuk skena 3D luas.
- **Build Settings:** Pilih backend compiler IL2CPP, aktifkan stripping level yang sesuai, dan kompresi tekstur target platform (ASTC untuk mobile, BC7 untuk PC).

## ## Best Practices
1. **Cache Referensi Komponen:** Jangan pernah memanggil `GetComponent<T>()` atau `Camera.main` di dalam method `Update()`; simpan referensinya di `Awake()` atau `Start()`.
2. **Hindari String Comparison pada Tags:** Gunakan `other.CompareTag("Player")` daripada `other.tag == "Player"` untuk menghindari alokasi string baru di memori.
3. **Patuhi Frame Rate Independence:** Kalikan perubahan pergerakan non-physics di `Update()` dengan `Time.deltaTime`.
4. **Matikan Raycast Target yang Tidak Perlu:** Hapus centang `Raycast Target` pada UI Image atau TextMeshPro yang tidak membutuhkan klik mouse/tap sentuh.
5. **Gunakan Addressables / AssetBundles:** Untuk proyek berukuran besar, pisahkan asset game agar dapat dimuat secara asinkron sesuai kebutuhan memori (RAM).

## ## Referensi Tools
- **Unity Editors & Profilers:** Unity Profiler, Frame Debugger, Memory Profiler, Memory Leak Detector.
- **Pustaka & Paket:** Unity Input System (New), UniTask, DOTween, TextMeshPro, Cinemachine.
- **IDE & Scripting:** Visual Studio, JetBrains Rider, VS Code dengan C# Dev Kit.
