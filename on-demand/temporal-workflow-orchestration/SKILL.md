---
name: temporal-workflow-orchestration
description: "Orkestrasi alur kerja terdistribusi Temporal.io, durable execution, dan saga pattern."
---

# Orkestrasi Alur Kerja Terdistribusi Temporal.io & Durable Execution

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan penguasaan arsitektur platform orkestrasi **Temporal.io**, konsep **Durable Execution**, pemisahan logika deterministik vs non-deterministik, serta implementasi **Saga Pattern** dengan kompensasi otomatis untuk transaksi mikro-layanan terdistribusi.

## Deskripsi
Temporal.io adalah sistem orkestrasi alur kerja terdistribusi (*distributed workflow engine*) berbasis open-source yang menjamin eksekusi kode aplikasi Anda tidak pernah gagal di tengah jalan akibat kegagalan infrastruktur, crash server, jaringan terputus, atau restart container. Paradigma ini dikenal sebagai **Durable Execution**.

Prinsip kerja fundamental Temporal bertumpu pada pemisahan tegas antara dua entitas:
1. **Workflows:** Kode orkestrasi yang mengoordinasikan alur bisnis. Workflow **wajib bersifat 100% deterministik**. Temporal merekonstruksi state workflow dengan memutar ulang (*event replay*) riwayat kejadian (*Event History*). Workflow dilarang melakukan operasi I/O langsung, memanggil API eksternal, membuat nomor acak, atau mengakses waktu sistem secara non-deterministik.
2. **Activities:** Unit kerja yang mengeksekusi efek samping (*side effects*) yang tidak deterministik, seperti pemanggilan REST/gRPC API, kueri database, pengiriman email, atau enkripsi file. Activities secara otomatis dilengkapi dengan mekanisme retry berulang yang dapat dikonfigurasi.

## Kapan Menggunakan
- **Transaksi Bisnis Terdistribusi Multi-Layanan:** Mengoordinasikan alur pembayaran, pemotongan saldo, reservasi inventaris, dan pengiriman barang (Saga Pattern).
- **Alur Kerja Berdurasi Panjang (*Long-Running Workflows*):** Menjalankan proses yang membutuhkan waktu tunggu berhari-hari, berbulan-bulan, hingga bertahun-tahun (misal: siklus langganan, human-in-the-loop approval).
- **Pipeline Pemrosesan Data Kritis:** Memastikan batch ETL atau transfer data finansial tidak mengalami duplikasi eksekusi atau kehilangan status saat worker mati mendadak.
- **Pengganti State Machine Manual & Cron Polling:** Mengeliminasi kebutuhan akan database state machine manual, database lock, dan skrip cron eksternal.

## Prosedur

### 1. Arsitektur Komponen Sistem Temporal
```text
[Aplikasi Klien]
       | (StartWorkflow)
       v
+-----------------------------------------------------------+
|                     TEMPORAL CLUSTER                      |
|  +-------------------+ +-----------------+ +------------+ |
|  |  Frontend Service | | Matching Service| |  History   | |
|  |     (gRPC API)    | |   (Task Queue)  | |  Service   | |
|  +-------------------+ +-----------------+ +------------+ |
|                            | (Persistensi Event History)  |
|                            v                              |
|               [PostgreSQL / MySQL / Cassandra]            |
+-----------------------------------------------------------+
       ^                                  ^
       | (Poll Workflow Task)             | (Poll Activity Task)
+-----------------------------------------------------------+
|                     TEMPORAL WORKER                       |
|   +--------------------------+ +------------------------+ |
|   | Deterministic Workflows  | | Non-Deterministic      | |
|   | (State & Orchestration)  | | Activities (I/O, APIs) | |
|   +--------------------------+ +------------------------+ |
+-----------------------------------------------------------+
```

### 2. Implementasi Saga Pattern Terdistribusi Menggunakan Go SDK
Pola Saga mengatur eksekusi langkah transaksi serial, dan jika salah satu langkah gagal, sistem secara otomatis mengeksekusi fungsi kompensasi (*undo/rollback*) dengan urutan terbalik (*LIFO - Last In, First Out*).

Berikut adalah implementasi lengkap Saga Pattern di Golang:

```go
package workflows

import (
	"errors"
	"time"

	"go.temporal.io/sdk/temporal"
	"go.temporal.io/sdk/workflow"
)

type OrderRequest struct {
	OrderID string
	UserID  string
	Amount  float64
}

// OrderFulfillmentWorkflow mengorkestrasikan proses order dengan Saga Compensation
func OrderFulfillmentWorkflow(ctx workflow.Context, req OrderRequest) (err error) {
	// 1. Konfigurasi Opsi Activity dengan Exponential Backoff Retry
	ao := workflow.ActivityOptions{
		StartToCloseTimeout: time.Minute * 2,
		RetryPolicy: &temporal.RetryPolicy{
			InitialInterval:    time.Second * 1,
			BackoffCoefficient: 2.0,
			MaximumInterval:    time.Second * 30,
			MaximumAttempts:    5,
		},
	}
	ctx = workflow.WithActivityOptions(ctx, ao)

	// Inisialisasi daftar fungsi kompensasi (Saga Stack)
	var compensations []func(workflow.Context)

	// Pastikan kompensasi dieksekusi jika workflow menghasilkan error
	defer func() {
		if err != nil {
			// Buat konteks baru yang terputus (disconnected) untuk eksekusi kompensasi
			// agar tidak dibatalkan jika workflow context dibatalkan (cancelled)
			compCtx, _ := workflow.NewDisconnectedContext(ctx)
			for i := len(compensations) - 1; i >= 0; i-- {
				compensations[i](compCtx)
			}
		}
	}()

	// --- LANGKAH 1: Reservasi Stok Inventaris ---
	var inventoryReserved bool
	err = workflow.ExecuteActivity(ctx, ReserveInventoryActivity, req.OrderID).Get(ctx, &inventoryReserved)
	if err != nil {
		return err // Keluar, belum ada kompensasi yang perlu dijalankan
	}
	// Daftarkan aksi kompensasi untuk membatalkan reservasi inventaris
	compensations = append(compensations, func(cCtx workflow.Context) {
		_ = workflow.ExecuteActivity(cCtx, CancelInventoryReservationActivity, req.OrderID).Get(cCtx, nil)
	})

	// --- LANGKAH 2: Potong Saldo / Tagih Pembayaran ---
	var paymentProcessed bool
	err = workflow.ExecuteActivity(ctx, ProcessPaymentActivity, req.UserID, req.Amount).Get(ctx, &paymentProcessed)
	if err != nil {
		// Pembayaran gagal! Defer akan otomatis mengeksekusi CancelInventoryReservationActivity
		return err
	}
	// Daftarkan aksi kompensasi untuk refund pembayaran
	compensations = append(compensations, func(cCtx workflow.Context) {
		_ = workflow.ExecuteActivity(cCtx, RefundPaymentActivity, req.UserID, req.Amount).Get(cCtx, nil)
	})

	// --- LANGKAH 3: Dispatch Pengiriman Barang ---
	var dispatchSuccess bool
	err = workflow.ExecuteActivity(ctx, DispatchShipmentActivity, req.OrderID).Get(ctx, &dispatchSuccess)
	if err != nil {
		// Pengiriman gagal! Defer akan refund pembayaran lalu batalkan inventaris
		return err
	}

	workflow.GetLogger(ctx).Info("Workflow Order Fulfillment Selesai dengan Sukses!", "OrderID", req.OrderID)
	return nil
}
```

### 3. Implementasi Activities (Tempat Eksekusi I/O Sebenarnya)
```go
package activities

import (
	"context"
	"fmt"
)

func ReserveInventoryActivity(ctx context.Context, orderID string) (bool, error) {
	fmt.Printf("[ACTIVITY] Mengunci stok gudang untuk pesanan: %s\n", orderID)
	// Logika database SQL UPDATE stock WHERE item_id ...
	return true, nil
}

func CancelInventoryReservationActivity(ctx context.Context, orderID string) error {
	fmt.Printf("[COMPENSATION] Mengembalikan stok gudang untuk pesanan: %s\n", orderID)
	return nil
}

func ProcessPaymentActivity(ctx context.Context, userID string, amount float64) (bool, error) {
	fmt.Printf("[ACTIVITY] Memproses pembayaran sejumlah Rp%.2f untuk user %s\n", amount, userID)
	// Pemanggilan Payment Gateway API (Stripe / Midtrans / Xendit)
	return true, nil
}

func RefundPaymentActivity(ctx context.Context, userID string, amount float64) error {
	fmt.Printf("[COMPENSATION] Melakukan refund transaksi kartu untuk user: %s\n", userID)
	return nil
}

func DispatchShipmentActivity(ctx context.Context, orderID string) (bool, error) {
	fmt.Printf("[ACTIVITY] Menghubungi kurir logistik untuk pickup order: %s\n", orderID)
	return true, nil
}
```

### 4. Interaksi Real-Time: Signals, Queries, dan Durable Timers
- **Durable Sleep (Tidak Memakan RAM / Thread):**
  ```go
  // Temporal menyimpan status ke database dan mematikan thread hingga waktu tiba
  workflow.Sleep(ctx, 24*time.Hour*30) // Menunggu 30 hari secara durable!
  ```
- **Menerima Sinyal Eksternal (Human Approval):**
  ```go
  var approvalSignal bool
  signalChan := workflow.GetSignalChannel(ctx, "ManagerApprovalSignal")
  signalChan.Receive(ctx, &approvalSignal)
  if !approvalSignal {
      return errors.New("persetujuan ditolak oleh manajer")
  }
  ```

## Best Practices
- **Kepatuhan Mutlak Aturan Determinisme:** Jangan gunakan `time.Now()` bawaan bahasa di dalam workflow; gunakan `workflow.Now(ctx)`. Jangan gunakan `rand.Intn()`; gunakan `workflow.SideEffect()` jika membutuhkan nilai acak/non-deterministik.
- **Definisikan Timeouts yang Masuk Akal:**
  - `StartToCloseTimeout`: Batas maksimum eksekusi satu percobaan activity.
  - `ScheduleToCloseTimeout`: Batas waktu total activity dari saat dijadwalkan hingga selesai (termasuk seluruh siklus retry).
- **Implementasikan Heartbeating pada Aktivitas Panjang:** Jika sebuah activity memproses transcoding video atau download file 1 jam, panggil `activity.RecordHeartbeat(ctx)` secara berkala agar Temporal tahu worker masih hidup.
- **Versioning Workflow Saat Mengubah Logika:** Gunakan `workflow.GetVersion(ctx, ...)` saat memodifikasi alur logika kode workflow yang sudah berjalan di production untuk menghindari crash saat Temporal melakukan event replay.

## Referensi Tools
- **CLI & Manajemen Cluster:** `temporal cli` (`temporal workflow start`, `temporal workflow show`).
- **Antarmuka Grafis:** Temporal Web UI (`http://localhost:8233`).
- **Cluster Deployment:** Official Temporal Docker Compose, Helm Charts untuk Kubernetes.
- **SDK Bahasa:** Go (`go.temporal.io/sdk`), TypeScript/JavaScript, Python, Java, .NET.
