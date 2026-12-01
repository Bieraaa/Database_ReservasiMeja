Database_ReservasiMeja

REST API untuk sistem reservasi meja restoran yang dibangun menggunakan FastAPI dan MySQL. Proyek ini mengintegrasikan API dengan database melalui stored procedure untuk mengelola data menu dan pelanggan.

Tech Stack

Python – Bahasa pemrograman.

FastAPI – Framework untuk membangun REST API.

MySQL – Relational Database Management System.

MySQL Connector/Python – Koneksi antara Python dan MySQL.

Pydantic – Validasi dan pengelolaan data request.

Uvicorn – ASGI server untuk menjalankan aplikasi FastAPI.

Project Structure

Database_ReservasiMeja/
│
├── src/
│   └── reservasiMeja/
│       ├── main.py
│       ├── database.py
│       ├── security.py
│       │
│       ├── routes/
│       │   ├── admin.py
│       │   └── pelanggan.py
│       │
│       └── Schema/
│           ├── menu.py
│           ├── customer.py
│           └── respons.py
│
├── .env.example
├── .gitignore
└── README.md

Features

Admin

Menambahkan data menu restoran.

Mengelola data menu melalui API.

Pelanggan

Melihat daftar menu restoran.

Menambahkan data pelanggan.

Database Integration

Menggunakan MySQL sebagai penyimpanan data.

Menggunakan stored procedure untuk menjalankan operasi database.

Menggunakan Pydantic untuk validasi data sebelum diproses oleh database.

Installation

1. Clone Repository

git clone https://github.com/Bieraaa/Database_ReservasiMeja.git

2. Masuk ke Directory Project

cd Database_ReservasiMeja

3. Buat Virtual Environment

python -m venv .venv

Aktifkan virtual environment pada Windows:

.venv\Scripts\activate

4. Install Dependencies

pip install fastapi uvicorn mysql-connector-python python-dotenv

Environment Configuration

Buat file .env di direktori utama project berdasarkan .env.example.

Sesuaikan konfigurasi berikut dengan database MySQL lokal:

DB_HOST=localhost
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=reservasimeja

Catatan: Jangan mengunggah file .env yang berisi kredensial database ke repository publik.

Running the Application

Jalankan aplikasi menggunakan Uvicorn:

uvicorn reservasiMeja.main:app --reload --app-dir src

Jika berhasil, API dapat diakses melalui:

http://127.0.0.1:8000

API Documentation

FastAPI menyediakan dokumentasi API secara otomatis melalui Swagger UI.

Buka alamat berikut setelah server berjalan:

http://127.0.0.1:8000/docs

Available Endpoints

Method

Endpoint

Description

GET

/

Memeriksa status API

POST

/admin/tambahMenu

Menambahkan menu restoran

GET

/pelanggan/lihatmenu

Melihat daftar menu

POST

/pelanggan/tambahCustomer

Menambahkan data pelanggan

Database

Database yang digunakan bernama reservasimeja dan menggunakan MySQL.

Aplikasi berkomunikasi dengan database melalui stored procedure untuk menjalankan proses pengelolaan data.

Developer

Database_ReservasiMeja

Developed by Bieraaa.

