# NEXORA AI

Aplikasi web AI berbasis Python Flask dengan login, penyimpanan chat SQLite, beberapa mode asisten, tema gelap/terang, dan UI responsif.

## 1. Persiapan
- Install Python 3.10 atau lebih baru.
- Buat akun dan API key di https://platform.openai.com/api-keys.
- Buka folder proyek di VS Code.

## 2. Jalankan di komputer
Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Buka `.env`, isi `OPENAI_API_KEY`, lalu ganti `SECRET_KEY` dengan nilai acak panjang.
```powershell
python app.py
```
Buka http://127.0.0.1:5000

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

## 3. Deploy agar bisa dilihat orang
1. Buat repository GitHub baru dan upload isi folder ini. Pastikan `.env` tidak ikut diunggah.
2. Buka https://render.com dan login.
3. Pilih **New > Web Service**, lalu hubungkan repository GitHub.
4. Isi Build Command: `pip install -r requirements.txt`
5. Isi Start Command: `gunicorn app:app`
6. Tambahkan Environment Variables:
   - `OPENAI_API_KEY` = API key milikmu
   - `SECRET_KEY` = string acak panjang
   - `OPENAI_MODEL` = model yang tersedia pada akun API kamu
7. Klik Deploy. Setelah status Live, buka URL `*.onrender.com`.

Catatan: layanan gratis dapat tidur setelah tidak aktif. SQLite pada filesystem hosting gratis bisa tidak persisten saat instance diganti/redeploy. Untuk penggunaan publik serius, gunakan PostgreSQL dan persistent storage.

## 4. Keamanan sebelum publik
- Jangan pernah commit `.env` atau membagikan API key.
- Ganti SECRET_KEY dengan nilai acak yang kuat.
- Aktifkan HTTPS (Render menyediakan HTTPS).
- Tambahkan CSRF protection, rate limiting, verifikasi email, reset password, dan moderasi sebelum menerima banyak pengguna.
- Untuk produksi multi-user, migrasikan SQLite ke PostgreSQL dan gunakan persistent database.
- Pantau penggunaan dan batas biaya API provider.

## Fitur versi awal
AI chat, 7 mode prompt, login/registrasi, riwayat percakapan, hapus data via endpoint, tema, responsive layout, health endpoint.
