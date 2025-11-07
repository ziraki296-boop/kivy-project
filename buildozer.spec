[app]
# --- Informasi aplikasi ---
title = MyApp
package.name = myapp
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

# --- File utama ---
# Tidak perlu tulis "main.py = main.py" (baris ini tidak dikenali oleh buildozer)
# Buildozer otomatis mencari file "main.py" di folder source.dir

# --- Library yang dibutuhkan ---
requirements = python3,kivy

# --- Pengaturan tampilan ---
orientation = portrait
fullscreen = 1

# --- Opsi tambahan ---
# icon.filename = %(source.dir)s/data/icon.png

[buildozer]
# --- Pengaturan buildozer ---
log_level = 2
warn_on_root = 1
# Tidak perlu "requirement.source = system" (bisa bikin error)
# Kalau mau pakai virtualenv cukup aktifkan sebelum build

# build_dir = ~/.buildozer  # opsional: simpan cache build di lokasi global

[android]
# --- Izin aplikasi ---
android.permissions = INTERNET,WRITE
