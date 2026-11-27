---
name: vulkan-ray-tracing-vkray
description: "Pipeline ray tracing Vulkan KHR, struktur akselerasi BLAS/TLAS, dan hit shaders."
---

# 🔮 Vulkan Hardware Ray Tracing (VK_KHR_ray_tracing_pipeline): BLAS/TLAS, SBT, & Shader Stages

Modul keahlian tingkat lanjut untuk mengimplementasikan pipeline grafis **Hardware Ray Tracing** pada antarmuka pemrograman aplikasi (API) **Vulkan** menggunakan ekstensi standar industri **VK_KHR_ray_tracing_pipeline** dan **VK_KHR_acceleration_structure**. Modul ini memandu arsitektur struktur akselerasi dua tingkat (BLAS/TLAS), perakitan Shader Binding Table (SBT), serta penulisan shader tahap *raygen*, *closest hit*, dan *miss*.

---

## ## Deskripsi
Sebelum standarisasi hardware ray tracing, simulasi pencahayaan fisik global (Global Illumination), bayangan lembut (Soft Shadows), dan pantulan cermin (Reflections) pada game engine mengandalkan pendekatan aproksimasi rasterisasi seperti Screen Space Reflections (SSR) atau Shadow Maps yang memiliki artefak visual tinggi.

Ekstensi Vulkan KHR memanfaatkan unit komputasi khusus perangkat keras GPU (seperti RT Cores pada NVIDIA atau Ray Accelerators pada AMD RDNA) melalui arsitektur terstruktur:
1. **Bottom-Level Acceleration Structure (BLAS)**: Mengompilasi geometri segitiga poligon mesh (vertex buffer dan index buffer) menjadi representasi pohon Bounding Volume Hierarchy (BVH) dalam format memori biner optimal yang dipahami hardware GPU.
2. **Top-Level Acceleration Structure (TLAS)**: Mengumpulkan kumpulan instans BLAS di ruang dunia (world space). Setiap instans memiliki matriks transformasi affine $3 \times 4$, ID kustom, bitmask visibilitas, dan offset index Shader Binding Table.
3. **Shader Binding Table (SBT)**: Buffer memori GPU yang memetakan relasi antara geometri pada BVH dengan shader group handle dan parameter descriptor yang relevan.
4. **Tahapan Shader Khusus (Ray Tracing Stages)**:
   - `raygen` (Ray Generation): Entry point komputasi sinar dari kamera ke ruang piksel layar.
   - `closesthit` (Closest Hit): Dieksekusi pada titik tabrakan sinar terdekat untuk kalkulasi material, BRDF, dan penembakan sinar sekunder.
   - `miss`: Dieksekusi jika sinar tidak menabrak geometri apapun (digunakan untuk sampling warna latar belakang langit / skybox).
   - `anyhit`: Filter opsional untuk penanganan transparansi tekstur (alpha cutout) sebelum tabrakan diverifikasi.

---

## ## Kapan Menggunakan
- **Pengembangan Mesin Game C++ Generasi Lanjut**: Membangun custom rendering engine dengan pencahayaan fotorealistis real-time.
- **Implementasi Efek Ray Tracing Real-Time**: Hard/soft ray-traced shadows, ambient occlusion (RTAO), akurasi pantulan air/kaca, dan indirect diffuse GI.
- **Simulasi Non-Grafis Berbasis Sinar**: Pelacakan rambatan gelombang akustik / audio reverb, simulasi sensor LIDAR robotik, dan radiometri fisik pada GPU.

---

## ## Prosedur & Implementasi Teknis

### 1. Inisialisasi Ekstensi & Properti Ray Tracing Perangkat
Pastikan ekstensi physical device diaktifkan saat membuat `VkDevice`:

```cpp
// Daftar ekstensi wajib untuk Vulkan Ray Tracing KHR
std::vector<const char*> requiredDeviceExtensions = {
    VK_KHR_RAY_TRACING_PIPELINE_EXTENSION_NAME,
    VK_KHR_ACCELERATION_STRUCTURE_EXTENSION_NAME,
    VK_KHR_DEFERRED_HOST_OPERATIONS_EXTENSION_NAME,
    VK_KHR_BUFFER_DEVICE_ADDRESS_EXTENSION_NAME,
    VK_KHR_SPIRV_1_4_EXTENSION_NAME,
    VK_KHR_SHADER_FLOAT_CONTROLS_EXTENSION_NAME
};

// Pengaturan fitur ray tracing pipeline
VkPhysicalDeviceRayTracingPipelineFeaturesKHR rtPipelineFeatures{};
rtPipelineFeatures.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_TRACING_PIPELINE_FEATURES_KHR;
rtPipelineFeatures.rayTracingPipeline = VK_TRUE;

VkPhysicalDeviceAccelerationStructureFeaturesKHR asFeatures{};
asFeatures.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_FEATURES_KHR;
asFeatures.accelerationStructure = VK_TRUE;
asFeatures.pNext = &rtPipelineFeatures;
```

### 2. Konstruksi Bottom-Level (BLAS) & Top-Level Acceleration Structure (TLAS)
Pembangunan struktur BVH geometri ke memori GPU:

```cpp
// 1. Definisikan geometri segitiga untuk BLAS
VkAccelerationStructureGeometryTrianglesDataKHR trianglesData{};
trianglesData.sType = VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_TRIANGLES_DATA_KHR;
trianglesData.vertexFormat = VK_FORMAT_R32G32B32_SFLOAT;
trianglesData.vertexData.deviceAddress = vertexBufferAddress;
trianglesData.vertexStride = sizeof(Vertex);
trianglesData.maxVertex = totalVertices;
trianglesData.indexType = VK_INDEX_TYPE_UINT32;
trianglesData.indexData.deviceAddress = indexBufferAddress;

VkAccelerationStructureGeometryKHR asGeometry{};
asGeometry.sType = VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_KHR;
asGeometry.geometryType = VK_GEOMETRY_TYPE_TRIANGLES_KHR;
asGeometry.flags = VK_GEOMETRY_OPAQUE_BIT_KHR;
asGeometry.geometry.triangles = trianglesData;

// 2. Dapatkan estimasi ukuran memori untuk build BLAS
VkAccelerationStructureBuildGeometryInfoKHR buildInfo{};
buildInfo.sType = VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_GEOMETRY_INFO_KHR;
buildInfo.type = VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR;
buildInfo.flags = VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_TRACE_BIT_KHR;
buildInfo.geometryCount = 1;
buildInfo.pGeometries = &asGeometry;

VkAccelerationStructureBuildSizesInfoKHR sizeInfo{};
sizeInfo.sType = VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_SIZES_INFO_KHR;
vkGetAccelerationStructureBuildSizesKHR(device, VK_ACCELERATION_STRUCTURE_BUILD_TYPE_DEVICE_KHR,
                                       &buildInfo, &primitiveCount, &sizeInfo);

// 3. Alokasikan buffer akselerasi dan scratch buffer pada VRAM
VkBuffer blasBuffer, scratchBuffer;
// ... (alokasi memori buffer via VMA atau vkAllocateMemory) ...

// 4. Eksekusi pembangunan BVH pada GPU command buffer
buildInfo.dstAccelerationStructure = blasHandle;
buildInfo.scratchData.deviceAddress = scratchBufferAddress;

VkAccelerationStructureBuildRangeInfoKHR rangeInfo{};
rangeInfo.primitiveCount = primitiveCount;
rangeInfo.primitiveOffset = 0;
const VkAccelerationStructureBuildRangeInfoKHR* pRangeInfo = &rangeInfo;

vkCmdBuildAccelerationStructuresKHR(commandBuffer, 1, &buildInfo, &pRangeInfo);
```

### 3. GLSL Shader Stages untuk Ray Tracing

#### a. Ray Generation Shader (`raygen.rgen`)
```glsl
#version 460
#extension GL_EXT_ray_tracing : require

layout(location = 0) rayPayloadEXT vec3 hitValue;

layout(binding = 0, set = 0) uniform accelerationStructureEXT topLevelAS;
layout(binding = 1, set = 0, rgba8) uniform image2D outputImage;
layout(binding = 2, set = 0) uniform CameraData {
    mat4 viewInverse;
    mat4 projInverse;
} cam;

void main() {
    const vec2 pixelCenter = vec2(gl_LaunchIDEXT.xy) + vec2(0.5);
    const vec2 inUV = pixelCenter / vec2(gl_LaunchSizeEXT.xy);
    vec2 d = inUV * 2.0 - 1.0;

    // Transformasi posisi piksel ke sinar ruang dunia
    vec4 origin = cam.viewInverse * vec4(0, 0, 0, 1);
    vec4 target = cam.projInverse * vec4(d.x, d.y, 1, 1);
    vec4 direction = cam.viewInverse * vec4(normalize(target.xyz), 0);

    float tMin = 0.001;
    float tMax = 10000.0;

    // Tembakkan sinar ke TLAS
    traceRayEXT(
        topLevelAS,              // Struktur akselerasi TLAS
        gl_RayFlagsOpaqueEXT,    // Flags penelusuran
        0xFF,                    // Cull mask 8-bit
        0,                       // SBT Record offset
        0,                       // SBT Record stride
        0,                       // Miss shader index
        origin.xyz,              // Titik asal sinar
        tMin,                    // Batas jarak minimum
        direction.xyz,           // Arah vektor sinar
        tMax,                    // Batas jarak maksimum
        0                        // Payload location ID
    );

    // Tuliskan warna hasil pantulan ke storage image
    imageStore(outputImage, ivec2(gl_LaunchIDEXT.xy), vec4(hitValue, 1.0));
}
```

#### b. Closest Hit Shader (`closesthit.rchit`)
```glsl
#version 460
#extension GL_EXT_ray_tracing : require

layout(location = 0) rayPayloadInEXT vec3 hitValue;
hitAttributeEXT vec2 attribs; // Koordinat Barycentric perpotongan

void main() {
    // Interpolasi koordinat barycentric
    const vec3 barycentricCoords = vec3(1.0 - attribs.x - attribs.y, attribs.x, attribs.y);
    
    // Perhitungan shading dasar (Lambertian diffuse)
    vec3 normal = vec3(0.0, 1.0, 0.0); // Normal geometri yang diinterpolasi
    vec3 lightDir = normalize(vec3(0.5, 1.0, 0.3));
    float diff = max(dot(normal, lightDir), 0.15);
    
    vec3 baseColor = vec3(0.8, 0.2, 0.2); // Warna material merah
    hitValue = baseColor * diff;
}
```

#### c. Miss Shader (`miss.rmiss`)
```glsl
#version 460
#extension GL_EXT_ray_tracing : require

layout(location = 0) rayPayloadInEXT vec3 hitValue;

void main() {
    // Pewarnaan gradien atmosfer langit jika tidak menabrak objek
    vec3 rayDir = normalize(gl_WorldRayDirectionEXT);
    float t = 0.5 * (rayDir.y + 1.0);
    vec3 skyColor = mix(vec3(1.0, 1.0, 1.0), vec3(0.3, 0.5, 0.9), t);
    hitValue = skyColor;
}
```

### 4. Eksekusi Penelusuran Sinar (`vkCmdTraceRaysKHR`)
Dispatcher pemanggilan komputasi ray tracing dari sisi host C++:

```cpp
// Panggil penelusuran sinar pada frame render loop
VkStridedDeviceAddressRegionKHR raygenRegion = sbt.GetRaygenRegion();
VkStridedDeviceAddressRegionKHR missRegion   = sbt.GetMissRegion();
VkStridedDeviceAddressRegionKHR hitRegion    = sbt.GetHitRegion();
VkStridedDeviceAddressRegionKHR callRegion{};

vkCmdTraceRaysKHR(
    commandBuffer,
    &raygenRegion,
    &missRegion,
    &hitRegion,
    &callRegion,
    renderWidth,
    renderHeight,
    1 // Depth dimensi Z
);
```

---

## ## Best Practices
1. **Penggunaan Flags Akselerasi yang Tepat**:
   - Gunakan `VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_TRACE_BIT_KHR` untuk lingkungan statis (gedung, tanah) guna meminimalkan latensi traversal sinar.
   - Gunakan `VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_BUILD_BIT_KHR` untuk model dinamis (karakter beranimasi skinning) yang perlu di-rebuild pada setiap frame.
2. **Kompaksi Struktur Akselerasi (BLAS Compaction)**:
   - Selalu lakukan query `VK_QUERY_TYPE_ACCELERATION_STRUCTURE_COMPACTED_SIZE_KHR` setelah build awal, lalu jalankan `vkCmdCopyAccelerationStructureKHR` dengan flag `VK_COPY_ACCELERATION_STRUCTURE_MODE_COMPACT_KHR`. Ini menghemat hingga **30%-50% memori VRAM**.
3. **Minimalkan Payload Size**:
   - Jaga ukuran `rayPayload` sekecil mungkin (gunakan bit packing atau representasi float terkompresi). Payload yang terlalu besar menguras register file SM GPU dan memangkas occupancy.
4. **Hindari Rekursi Mendalam di Shader**:
   - Setel `maxPipelineRayRecursionDepth = 1` atau `2`. Alih-alih melakukan rekursi tak terbatas di closest hit shader, gunakan loop iterative di ray generation shader untuk mengumpulkan pantulan bounce multi-pantulan.

---

## ## Referensi Tools
- **Vulkan Documentation:** Khronos Group `VK_KHR_ray_tracing_pipeline`
- **Compiler GLSL ke SPIR-V:** `glslangValidator -V --target-env vulkan1.2 shader.rgen -o shader.rgen.spv`
- **NVIDIA Ray Tracing Tutorial:** https://nvpro-samples.github.io/vk_raytracing_tutorial_KHR/
- **Vulkan Memory Allocator (VMA):** GPUOpen VMA dengan dukungan buffer device address
