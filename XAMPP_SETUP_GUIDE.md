# 🚀 Panduan Setup RAB Otomatis di Local Machine (XAMPP)

Aplikasi sudah dimigrasi dari **MongoDB → MySQL** sehingga compatible dengan XAMPP! 

---

## 📋 Daftar File Backend yang Berubah

| File | Status | Deskripsi |
|------|--------|-----------|
| `backend/server.py` | ⚠️ **DIUBAH** | Pakai SQLAlchemy ORM, query SQL |
| `backend/database.py` | ✨ **BARU** | Setup koneksi MySQL/SQLAlchemy |
| `backend/db_models.py` | ✨ **BARU** | ORM models untuk MySQL |
| `backend/seed_data.py` | ⚠️ **DIUBAH** | Seed pakai SQLAlchemy bulk insert |
| `backend/requirements.txt` | ⚠️ **DIUBAH** | Hapus motor/pymongo, tambah sqlalchemy/pymysql |
| `backend/.env` | ⚠️ **DIUBAH** | Pakai `DATABASE_URL` bukan `MONGO_URL` |
| `backend/models.py` | ✅ **TETAP** | Pydantic schemas tidak berubah |
| `backend/auth.py` | ✅ **TETAP** | Auth tidak berubah |
| `frontend/*` | ✅ **TETAP** | Frontend tidak ada perubahan |

> Anda perlu **copy ulang** file-file yang berubah/baru di atas.

---

## ⚙️ Setup Step-by-Step

### **STEP 1: Setup XAMPP & Database** 🗄️

1. **Buka XAMPP Control Panel**
2. **Start Apache** dan **Start MySQL**

   ![XAMPP Start](https://i.imgur.com/example.png)

3. **Buka phpMyAdmin** di browser: `http://localhost/phpmyadmin`

4. **Buat database baru**:
   - Klik tab **"Databases"** (atau "Basis data")
   - Database name: `rab_otomatis`
   - Collation: `utf8mb4_unicode_ci`
   - Klik **Create**

   ✅ Database `rab_otomatis` siap digunakan!

---

### **STEP 2: Setup Backend** 🐍

```bash
# Masuk ke folder backend
cd backend

# (Recommended) Buat virtual environment
python -m venv venv

# Aktifkan venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Edit file `backend/.env`** sesuai konfigurasi XAMPP Anda:

```env
DATABASE_URL="mysql+pymysql://root:@localhost:3306/rab_otomatis?charset=utf8mb4"
CORS_ORIGINS="*"
SECRET_KEY="ubah-key-ini-untuk-keamanan"
```

> 💡 **XAMPP default**: user = `root`, password = (kosong), host = `localhost`, port = `3306`

**Format DATABASE_URL:**
```
mysql+pymysql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME?charset=utf8mb4
```

**Contoh jika XAMPP punya password:**
```env
DATABASE_URL="mysql+pymysql://root:passwordku@localhost:3306/rab_otomatis?charset=utf8mb4"
```

**Seed master data ke MySQL:**
```bash
python seed_data.py
```

Output yang diharapkan:
```
Creating database tables...
Database tables created successfully
Starting data seeding...
  Seeded 370 bahan items
  Seeded 36 upah items
  Seeded 417 HSP items
  Admin user created: admin@rab.com / admin123
=== SEEDING COMPLETE ===
```

> ✨ Tables otomatis dibuat: `users`, `master_bahan`, `master_upah`, `master_hsp`, `projects`, `volume_calculations`, `rab_calculations`

**Run backend server:**
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

✅ Backend running di `http://localhost:8001`

**Test:**
```bash
# Buka browser: http://localhost:8001/api/
# Harus return: {"message":"RAB Otomatis API","version":"2.0","database":"MySQL"}
```

---

### **STEP 3: Setup Frontend** ⚛️

**Buka terminal baru** (biarkan backend running):

```bash
cd frontend
yarn install
```

**Edit `frontend/.env`:**
```env
REACT_APP_BACKEND_URL=http://localhost:8001
WDS_SOCKET_PORT=443
```

**Run frontend:**
```bash
yarn start
```

✅ Browser auto-open di `http://localhost:3000`

---

### **STEP 4: Login & Test** 🔐

**Login dengan akun admin default:**
- 📧 Email: `admin@rab.com`
- 🔑 Password: `admin123`

---

## 🗄️ Verifikasi di phpMyAdmin

Buka `http://localhost/phpmyadmin` → pilih database `rab_otomatis`:

| Tabel | Records |
|-------|---------|
| `users` | 1 (admin) |
| `master_bahan` | 370 |
| `master_upah` | 36 |
| `master_hsp` | 417 |
| `projects` | (kosong, akan terisi saat buat proyek) |
| `volume_calculations` | (kosong) |
| `rab_calculations` | (kosong) |

---

## 🐛 Troubleshooting

### ❌ `Access denied for user 'root'@'localhost'`
**Solusi**: 
- Pastikan MySQL XAMPP running
- Cek `DATABASE_URL` di `.env` sesuai password XAMPP Anda
- Default XAMPP: password kosong → `mysql+pymysql://root:@localhost:3306/...`

### ❌ `Can't connect to MySQL server`
**Solusi**:
- Buka XAMPP Control Panel
- Klik **Start** pada MySQL
- Pastikan port 3306 tidak dipakai aplikasi lain

### ❌ `Unknown database 'rab_otomatis'`
**Solusi**:
- Buat database di phpMyAdmin dulu (STEP 1)
- Atau jalankan SQL: `CREATE DATABASE rab_otomatis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`

### ❌ `Module not found: sqlalchemy / pymysql`
**Solusi**: 
```bash
pip install -r requirements.txt
```

### ❌ Frontend tidak bisa connect ke backend
**Solusi**:
- Pastikan backend running di port 8001
- Cek `REACT_APP_BACKEND_URL` di `frontend/.env`
- Restart frontend setelah edit `.env`

### ❌ Port 8001 sudah dipakai
**Solusi**:
```bash
# Run di port lain
uvicorn server:app --host 0.0.0.0 --port 8002 --reload
# Ubah REACT_APP_BACKEND_URL di frontend/.env: http://localhost:8002
```

---

## 🎯 Setelah Setup Berhasil

Anda bisa:
1. **Login** dengan admin@rab.com / admin123
2. **Buat user baru** untuk tim Anda (Manajemen User)
3. **Buat proyek** pertama
4. **Input Volume** (Excel-like table)
5. **Hitung RAB** (dengan HSP search)
6. **Lihat Rekapitulasi** otomatis
7. **Export ke Excel/PDF**

---

## 📊 Backup & Restore Database

### Backup database:
1. Buka phpMyAdmin
2. Pilih database `rab_otomatis`
3. Klik tab **Export**
4. Format: **SQL**
5. Klik **Go** → download file `.sql`

### Restore database:
1. Buka phpMyAdmin
2. Pilih database `rab_otomatis`
3. Klik tab **Import**
4. Pilih file `.sql` backup
5. Klik **Go**

---

## 🔒 Production Tips

Jika nanti mau deploy ke production:

1. **Ganti SECRET_KEY** di `.env` (generate random 32+ chars)
2. **Set CORS_ORIGINS** ke domain spesifik (bukan `*`)
3. **Buat MySQL user khusus** (bukan root)
4. **Aktifkan HTTPS**
5. **Backup otomatis** database tiap hari

---

## ✨ Selesai!

Aplikasi RAB Otomatis siap digunakan dengan XAMPP MySQL! 🎉

**Butuh bantuan?** Beritahu saya jika ada error atau pertanyaan. 💪
