Database_ReservasiMeja

REST API untuk sistem reservasi meja restoran yang dibangun menggunakan FastAPI dan MySQL. Proyek ini mengintegrasikan API dengan database melalui stored procedure untuk mengelola data menu, pelanggan, reservasi, pesanan, dan pembayaran.

## Tech Stack

- Python
- FastAPI
- MySQL
- MySQL Connector/Python
- Pydantic
- Uvicorn
- PyJWT untuk autentikasi admin
- pwdlib dengan Argon2 untuk hashing password admin

## Project Structure

```text
Database_ReservasiMeja/
├── src/
│   └── reservasiMeja/
│       ├── main.py
│       ├── database.py
│       ├── security.py
│       ├── routes/
│       │   ├── admin.py
│       │   ├── auth.py
│       │   └── pelanggan.py
│       └── Schema/
│           ├── auth.py
│           ├── customer.py
│           ├── meja.py
│           ├── menu.py
│           ├── pembayaran.py
│           ├── pesanan.py
│           ├── reservasi.py
│           └── respons.py
├── .env.example
├── .gitignore
└── README.md
```

## Installation

1. Clone repository:

   ```bash
   git clone https://github.com/Bieraaa/Database_ReservasiMeja.git
   cd Database_ReservasiMeja
   ```

2. Create and activate virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install fastapi uvicorn mysql-connector-python python-dotenv "pwdlib[argon2]" PyJWT
   ```

4. Create a `.env` file in the project root based on `.env.example`. Fill in the MySQL settings.

5. Generate a JWT secret key:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

   Put the generated value in `JWT_SECRET_KEY`. Never commit the real `.env` file or share the secret key.

## Database Preparation

The database name used by the application is configured through `DB_NAME`. The application expects the existing stored procedures used by the route functions.

For admin authentication, the database must also contain an `admin` table with at least these columns:

- `idAdmin`
- `username`
- `password_hash`
- `aktif`

The password stored in `password_hash` must be generated using the Argon2 password hashing helper, not stored as plain text.

## Run the Application

```powershell
uvicorn reservasiMeja.main:app --reload --app-dir src
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## Authentication

Use `POST /admin/login` with the admin username and password. Copy the returned `access_token`, then click **Authorize** in Swagger UI and enter the token as a Bearer token.

All endpoints grouped under the **Admin** tag require a valid JWT belonging to an active admin account. The public menu, table availability, and customer endpoints are not admin-protected.

## Important Security Scope

Admin JWT protection is implemented at the API route layer. Reservation access-token helpers exist in `security.py`, but customer reservation ownership is not yet enforced on the customer endpoints. Do not treat reservation IDs alone as proof of ownership. That part requires the matching database table and integration into reservation creation, order, reservation-detail, and payment endpoints.
