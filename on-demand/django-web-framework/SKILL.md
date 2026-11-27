---
name: django-web-framework
description: "Pengembangan web Python Django, ORM query optimization, middleware."
---

# 🐍 Django Enterprise Full-Stack & REST Web Framework

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas arsitektur backend dan full-stack Python menggunakan Django, meliputi optimasi ORM tingkat lanjut, pipeline middleware, Django REST Framework (DRF), dan kustomisasi dashboard Django Admin.

## ## Deskripsi
Django adalah framework web Python "batteries-included" tingkat tinggi yang mendorong pengembangan cepat dan desain bersih serta pragmatis. Keahlian ini mencakup pengelolaan siklus hidup aplikasi Django, mitigasi masalah query ORM N+1, pengamanan pipeline request-response dengan middleware kustom, pembangunan API web terstandarisasi dengan DRF / Django Ninja, serta pengayaan antarmuka administrasi internal.

## ## Kapan Menggunakan
- Membangun aplikasi backend Python monolitik atau decoupled API dengan struktur enterprise yang stabil dan teruji.
- Mengelola skema basis data relasional kompleks (PostgreSQL/MySQL/SQLite) dengan sistem migrasi otomatis bawaan Django.
- Membangun RESTful API berskala besar dengan autentikasi (Token, JWT, Session), throttle rate, dan pagination.
- Mengembangkan panel administrasi back-office yang kaya fitur untuk operasi data internal secara instan.
- Menerapkan arsitektur keamanan ketat terhadap serangan web umum (CSRF, XSS, SQL Injection, Clickjacking).

## ## Prosedur

### 1. Inisialisasi Proyek & Konfigurasi Modular
- Buat virtual environment (`python -m venv .venv`) dan install dependensi (`pip install django djangorestframework`).
- Inisialisasi struktur modular:
  ```bash
  django-admin startproject config .
  python manage.py startapp core
  python manage.py startapp authentication
  ```
- Terapkan pemisahan settings modular (`config/settings/base.py`, `local.py`, `production.py`).
- Konfigurasi variabel lingkungan sensitif menggunakan `django-environ` atau `python-decouple`.

### 2. Optimasi Database & Django ORM
- Hindari masalah N+1 queries dengan relasi eager loading:
  - Gunakan `select_related()` untuk relasi ForeignKey dan OneToOne (SQL JOIN tunggal).
  - Gunakan `prefetch_related()` untuk relasi ManyToMany dan reverse ForeignKey.
- Manfaatkan agregasi dan anotasi:
  ```python
  from django.db.models import Count, F, Q
  active_users = User.objects.annotate(
      order_count=Count('orders', filter=Q(orders__status='completed'))
  ).filter(order_count__gt=5).select_related('profile')
  ```
- Terapkan database indexing (`db_index=True`, `indexes=[models.Index(...)]`) pada kolom pencarian dan filter frekuensi tinggi.
- Gunakan `only()` atau `defer()` saat mengambil entitas dengan kolom teks besar untuk menghemat alokasi memori RAM.

### 3. Pembangunan REST API (DRF & Django Ninja)
- Rancang Serializer terstruktur:
  ```python
  from rest_framework import serializers, viewsets
  from .models import Product

  class ProductSerializer(serializers.ModelSerializer):
      class Meta:
          model = Product
          fields = ['id', 'sku', 'name', 'price', 'created_at']
          read_only_fields = ['id', 'created_at']
  ```
- Manfaatkan `ModelViewSet` dengan `permission_classes` (`IsAuthenticated`, `IsAdminUser`, atau custom permissions).
- Pasang JWT authentication menggunakan `djangorestframework-simplejwt`.
- Konfigurasi throttling dan pagination global di `REST_FRAMEWORK` settings.

### 4. Middleware Kustom & Pipeline Request
- Buat middleware untuk interceptor request dan response:
  ```python
  class RequestLatencyLoggingMiddleware:
      def __init__(self, get_response):
          self.get_response = get_response

      def __call__(self, request):
          import time
          start = time.perf_counter()
          response = self.get_response(request)
          duration = time.perf_counter() - start
          response['X-Process-Time'] = f"{duration:.4f}s"
          return response
  ```

### 5. Kustomisasi Django Admin
- Daftarkan Model dengan `ModelAdmin` yang dioptimasi:
  - Definisikan `list_display`, `list_filter`, `search_fields`, dan `ordering`.
  - Pasang `autocomplete_fields` atau `raw_id_fields` untuk relasi foreign key dengan volume ribuan baris data.
  - Terapkan custom action untuk batch processing (misal: "Approve Selected Users").
  - Optimasi query admin dengan meng-override `get_queryset()` menggunakan `select_related`.

## ## Best Practices
1. **Jangan Taruh Business Logic di Views:** Terapkan Service Pattern atau Domain Selectors (pisahkan logika bisnis ke dalam file `services.py` dan query ke `selectors.py`).
2. **Kendalikan Migrasi:** Jangan pernah menghapus file migrasi yang telah di-apply di production. Selalu jalankan `makemigrations --check --dry-run` pada pipeline CI/CD.
3. **Audit Query Database:** Gunakan `django-debug-toolbar` di lingkungan lokal atau `django-silk` untuk menginspeksi query SQL dan mendeteksi duplikasi query secara instan.
4. **Celery untuk Background Jobs:** Delegasikan tugas komputasi berat, pengiriman email, dan integrasi webhook ke Celery worker dengan Redis broker.
5. **Keamanan Produksi:** Pastikan `DEBUG = False`, pasang `ALLOWED_HOSTS`, aktifkan `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, dan `CSRF_COOKIE_SECURE`.

## ## Referensi Tools
- **CLI Commands:** `python manage.py runserver`, `makemigrations`, `migrate`, `collectstatic`, `shell_plus`.
- **Ekosistem Pustaka:** `djangorestframework`, `django-cors-headers`, `django-filter`, `celery`, `django-debug-toolbar`, `gunicorn`, `uvicorn`.
