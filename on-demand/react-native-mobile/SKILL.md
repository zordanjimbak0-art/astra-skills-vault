---
name: react-native-mobile
description: "Pembuatan aplikasi mobile React Native dengan hot reload."
---

# ⚛️ React Native Cross-Platform Mobile Engineering

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas rekayasa aplikasi mobile Android dan iOS menggunakan ekosistem React Native, arsitektur baru (New Architecture/Fabric & TurboModules), state management modern, serta integrasi modul native.

## ## Deskripsi
React Native memungkinkan pengembang membangun aplikasi seluler native sesungguhnya menggunakan TypeScript/JavaScript dan paradigma React deklaratif. Keahlian ini mencakup pemanfaatan Fast Refresh (hot reload), orkestrasi alur navigasi hierarkis dan tab dengan React Navigation / Expo Router, pengelolaan data asinkron (TanStack Query, Zustand), bridging modul native tingkat rendah (C++/Java/Kotlin/Swift), serta optimasi runtime engine Hermes.

## ## Kapan Menggunakan
- Membangun atau memelihara aplikasi seluler untuk Android dan iOS dengan siklus pengembangan cepat dan basis kode tunggal.
- Mengintegrasikan antarmuka reaktif berbasis komponen dengan animasi berkinerja tinggi (Reanimated 3, Gesture Handler).
- Melakukan migrasi atau penerapan arsitektur modern React Native (Fabric Renderer dan TurboModule system).
- Mengonfigurasi modul native kustom melalui Native Modules / JSI (JavaScript Interface) saat pustaka pihak ketiga tidak memadai.
- Melakukan profiling FPS, konsumsi RAM, dan ukuran binary (APK/AAB/IPA) pada proyek React Native CLI maupun Expo (Managed & Bare).

## ## Prosedur

### 1. Inisialisasi Proyek & Arsitektur Direktori
- Inisialisasi proyek menggunakan Expo CNG (Continuous Native Generation) atau React Native Community CLI:
  ```bash
  npx create-expo-app@latest MyApp --template blank-typescript
  # atau
  npx @react-native-community/cli@latest init MyApp --template react-native-template-typescript
  ```
- Struktur direktori modular:
  - `src/api/` (client HTTP axios/ky, endpoint definitions)
  - `src/components/` (komponen UI atomik, reusable UI kit)
  - `src/navigation/` (navigasi stack, bottom-tabs, drawer config)
  - `src/screens/` (halaman antarmuka pengguna)
  - `src/stores/` (Zustand state slices atau Redux Toolkit)
  - `src/hooks/` (custom React hooks)
  - `src/native/` (bridge & wrappers native module)

### 2. Navigasi & Pola Transisi Layar
- Implementasikan `@react-navigation/native` dengan `@react-navigation/native-stack` atau Expo Router berbasis file-system.
- Buat skema type-safety untuk parameter rute (contoh: `RootStackParamList`).
- Manfaatkan `react-native-screens` untuk rendering native UIViewController / Fragment guna menghemat memori.
- Konfigurasikan deep linking URL scheme (`myapp://`) dan Universal Links / App Links.

### 3. State Management & Asynchronous Data Fetching
- Gunakan **Zustand** untuk client state yang ringan, bebas boilerplate, dan reaktif di luar konteks React:
  ```typescript
  import { create } from 'zustand';
  interface AuthState {
    token: string | null;
    setToken: (token: string | null) => void;
  }
  export const useAuthStore = create<AuthState>((set) => ({
    token: null,
    setToken: (token) => set({ token }),
  }));
  ```
- Gunakan **TanStack Query (React Query)** untuk server state: caching otomatis, refetch saat reconnect, pagination, dan optimasi query invalidation.
- Persistensi data lokal dengan `react-native-mmkv` (jauh lebih cepat daripada AsyncStorage).

### 4. Komunikasi Native Bridge & TurboModules
- **Legacy Bridge:** Buat class native mewarisi `ReactContextBaseJavaModule` (Android) atau implementasi `RCTBridgeModule` (iOS) dengan `@ReactMethod`.
- **New Architecture (TurboModules & Codegen):**
  - Buat spesifikasi TypeScript / Flow (`Spec.ts`).
  - Generate C++ glue code dengan Codegen otomatis.
  - Implementasikan fungsi secara sinkron/asinkron melalui JSI tanpa serialisasi JSON berulang.

### 5. Optimasi Performa UI & Animasi
- Aktifkan engine **Hermes** di `android/app/build.gradle` dan `ios/Podfile` untuk waktu start-up instan dan jejak memori kecil.
- Gunakan `react-native-reanimated` untuk menjalankan animasi langsung pada UI thread (native 60-120 FPS) tanpa membebani JS thread.
- Hindari render berulang pada list besar dengan menggunakan `@shopify/flash-list` sebagai pengganti `FlatList` konvensional.

## ## Best Practices
1. **Hindari Anonymous Functions di Render Callback:** Gunakan `useCallback` dan `useMemo` dengan dependensi yang tepat, terutama pada props item renderer list.
2. **Prioritaskan Native Driver:** Selalu sertakan `useNativeDriver: true` jika menggunakan Animated API bawaan, atau beralih sepenuhnya ke Reanimated.
3. **Manajemen Keyboard & Layar Aman:** Bungkus layout interaktif dengan `KeyboardAvoidingView` atau pustaka `react-native-keyboard-controller` serta `SafeAreaProvider`.
4. **Validasi Skema & Type Safety:** Gunakan TypeScript dengan strict mode dan validasi respons API dengan `zod`.
5. **Keamanan Kredensial:** Jangan simpan token JWT rahasia di plain storage; gunakan `expo-secure-store` atau `react-native-keychain`.

## ## Referensi Tools
- **CLI & Bundler:** Metro Bundler, Expo CLI, EAS (Expo Application Services), Android Studio, Xcode.
- **Debugging & Profiling:** React Native DevTools, Flipper, Reactotron, Flashlight (performa benchmark).
- **Library Kunci:** `react-native-reanimated`, `react-native-gesture-handler`, `@shopify/flash-list`, `react-native-mmkv`, `zustand`, `@tanstack/react-query`.
