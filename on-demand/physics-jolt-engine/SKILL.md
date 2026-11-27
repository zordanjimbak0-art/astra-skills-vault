---
name: physics-jolt-engine
description: "Integrasi physics engine Jolt C++, rigid body collision, dan character virtual."
---

# 🚀 Jolt Physics Engine Integration & Simulation

Modul keahlian tingkat tinggi untuk mengintegrasikan, mengonfigurasi, dan mengoptimalkan engine simulasi fisika **Jolt Physics** (digunakan pada game AAA seperti *Horizon Forbidden West*) dalam aplikasi game C++ modern.

---

## 1. Arsitektur & Keunggulan Jolt Physics
- **Multi-Core Scaling Ekstrem**: Didesain dari awal untuk arsitektur CPU multicore modern (JobSystem thread pool kustom, SIMD AVX2/SSE4).
- **Determinisme & Stabilitas Numerik**: Memberikan simulasi fisika yang deterministik dan stabil pada time step diskrit.
- **Continuous Collision Detection (CCD)**: Mencegah efek *tunneling* pada peluru atau objek berkecepatan tinggi menembus dinding tipis.
- **Virtual Character Controller**: Kontroler pergerakan karakter tingkat lanjut dengan *step-up*, lereng curam, *slide*, dan interaksi platform bergerak.

---

## 2. Inisialisasi & Setup Jolt Physics System

Implementasi boilerplate setup inisialisasi Jolt Physics di C++:

```cpp
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemThreadPool.h>
#include <Jolt/Physics/PhysicsSettings.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <Jolt/Physics/Body/BodyActivationListener.h>

// Layer object collision
namespace Layers {
    static constexpr JPH::ObjectLayer NON_MOVING = 0;
    static constexpr JPH::ObjectLayer MOVING = 1;
    static constexpr JPH::ObjectLayer NUM_LAYERS = 2;
};

// Filter tabrakan object vs broadphase layer
class BPLayerInterfaceImpl final : public JPH::BroadPhaseLayerInterface {
public:
    BPLayerInterfaceImpl() {
        mObjectToBroadPhase[Layers::NON_MOVING] = JPH::BroadPhaseLayer(0);
        mObjectToBroadPhase[Layers::MOVING]     = JPH::BroadPhaseLayer(1);
    }
    virtual JPH::uint GetNumBroadPhaseLayers() const override { return 2; }
    virtual JPH::BroadPhaseLayer GetBroadPhaseLayer(JPH::ObjectLayer inLayer) const override {
        return mObjectToBroadPhase[inLayer];
    }
private:
    JPH::BroadPhaseLayer mObjectToBroadPhase[Layers::NUM_LAYERS];
};

class PhysicsWorld {
public:
    void init() {
        JPH::RegisterTypes();
        mTempAllocator = new JPH::TempAllocatorImpl(10 * 1024 * 1024); // 10MB pre-allocated
        mJobSystem = new JPH::JobSystemThreadPool(JPH::cMaxPhysicsJobs, JPH::cMaxPhysicsBarriers, 
                                                  std::thread::hardware_concurrency() - 1);

        const JPH::uint cMaxBodies = 10240;
        const JPH::uint cNumBodyMutexes = 0;
        const JPH::uint cMaxBodyPairs = 10240;
        const JPH::uint cMaxContactConstraints = 10240;

        mPhysicsSystem.Init(cMaxBodies, cNumBodyMutexes, cMaxBodyPairs, cMaxContactConstraints,
                            mBPLayerInterface, mObjectVsBroadphaseFilter, mObjectVsObjectFilter);
    }

    JPH::BodyID createRigidBox(const JPH::Vec3& pos, const JPH::Vec3& halfExtents, bool isDynamic) {
        JPH::BodyInterface& bodyInterface = mPhysicsSystem.GetBodyInterface();
        JPH::BoxShapeSettings shapeSettings(halfExtents);
        JPH::ShapeSettings::ShapeResult shapeResult = shapeSettings.Create();
        JPH::ShapeRefC shape = shapeResult.Get();

        JPH::BodyCreationSettings bodySettings(shape, pos, JPH::Quat::sIdentity(),
            isDynamic ? JPH::EMotionType::Dynamic : JPH::EMotionType::Static,
            isDynamic ? Layers::MOVING : Layers::NON_MOVING);

        JPH::Body* body = bodyInterface.CreateBody(bodySettings);
        bodyInterface.AddBody(body->GetID(), isDynamic ? JPH::EActivation::Activate : JPH::EActivation::DontActivate);
        return body->GetID();
    }

    void update(float deltaTime) {
        // Step simulasi dengan fixed collision steps
        const int cCollisionSteps = 1;
        mPhysicsSystem.Update(deltaTime, cCollisionSteps, mTempAllocator, mJobSystem);
    }

private:
    JPH::TempAllocatorImpl* mTempAllocator = nullptr;
    JPH::JobSystemThreadPool* mJobSystem = nullptr;
    BPLayerInterfaceImpl mBPLayerInterface;
    // Layer filters...
    JPH::PhysicsSystem mPhysicsSystem;
};
```

---

## 3. Best Practices & Optimasi Performa Jolt
1. **Pemanfaatan Memory Pre-Allocation**: Alokasikan `TempAllocator` secukupnya (misal 10MB - 32MB) di awal start-up untuk menghindari overhead memori heap runtime saat broadphase collision query.
2. **Fixed Time Step**: Selalu jalankan `PhysicsSystem::Update` pada interval delta waktu konstan (misal `1.0f / 60.0f` detik) dengan accumulator loop untuk mencegah inkonsistensi fisika saat frame rate fluktuatif.
3. **Compound Shapes untuk Mesh Kompleks**: Hindari penggunaan mesh triangle dinamis untuk objek bergerak; gantikan dengan kombinasi shape primitif (Box, Sphere, Capsule, Convex Hull) untuk efisiensi komputasi GJK/EPA.
4. **Sleep Threshold Tuning**: Biarkan objek yang tidak bergerak masuk ke mode `Sleeping` agar CPU thread tidak membuang waktu memproses integrasi posisi yang tidak berubah.

---

## 4. Referensi Tools & Repositori
- **JoltPhysics GitHub**: `https://github.com/jrouwe/JoltPhysics`
- **Jolt Viewer & Samples**: Tool debug resmi visualisasi kontak, normal, broadphase tree, dan stress test.
- **Godot Jolt Plugin**: Porting resmi Jolt Engine ke Godot 4 untuk performa fisika 3D hingga 3x lebih cepat dibanding engine bawaan.
