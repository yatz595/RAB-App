# RAB Otomatis Web Application - Product Requirements Document

## Original Problem Statement
User uploaded **RAB Otomatis V2-2025.xlsb** (Excel Binary Workbook for Rencana Anggaran Biaya / Project Cost Budget Plan) and requested to convert it into a web application.

## User Choices
1. **Features**: All calculation features (Volume, RAB, Rekapitulasi)
2. **User Access**: Multi-user dalam satu perusahaan dengan login & role management
3. **Data Management**: Combination (default from Excel + user can edit)
4. **Export**: Excel + PDF
5. **UI Design**: Mirip layout Excel (familiar untuk user)

## Architecture

### Backend (FastAPI + MySQL + JWT)
- **Server**: FastAPI on port 8001
- **Database**: MySQL/MariaDB (compatible with XAMPP)
- **ORM**: SQLAlchemy 2.0 (sync mode with pymysql)
- **Auth**: JWT with bcrypt password hashing
- **Files**:
  - `/app/backend/server.py` - Main API with all endpoints
  - `/app/backend/models.py` - Pydantic schemas for API
  - `/app/backend/db_models.py` - SQLAlchemy ORM models
  - `/app/backend/database.py` - DB connection setup
  - `/app/backend/auth.py` - Authentication helpers
  - `/app/backend/seed_data.py` - Master data seeding from Excel

### Frontend (React + Tailwind CSS)
- **Framework**: React 19 with React Router
- **Styling**: Tailwind CSS with custom Excel-like theme
- **Files**:
  - `/app/frontend/src/App.js` - Router setup
  - `/app/frontend/src/contexts/AuthContext.js` - Auth state
  - `/app/frontend/src/pages/` - All pages
  - `/app/frontend/src/components/project/` - Project tabs

## User Personas
1. **Admin**: Full system access (master data, users, all projects)
2. **Project Manager**: Create & manage own projects
3. **Estimator**: Input volume & RAB data
4. **Viewer**: Read-only access

## Features Implemented (January 29, 2026)

### Authentication & Users
- ✅ Login/Register with JWT
- ✅ Role-based access control (4 roles)
- ✅ User management (admin only)
- ✅ Security: public registration limited to viewer/estimator

### Master Data
- ✅ Master Bahan (370 items seeded from Excel)
- ✅ Master Upah (36 items seeded from Excel)
- ✅ Master HSP (417 items seeded from Excel) with categories
- ✅ Full CRUD for admin, search & filter

### Project Management
- ✅ Create/Edit/Delete projects
- ✅ Project metadata (nama, lokasi, pemilik, dates, status, nilai kontrak)
- ✅ Per-user project access with admin override

### Calculations
- ✅ **Volume Calculation**: Auto-compute volume = P × L × T × Jumlah
- ✅ Category-based input (13 default categories)
- ✅ **RAB Calculation**: Auto-pull from Volume, integrate with HSP master
- ✅ HSP search dropdown for selecting unit prices
- ✅ Auto-compute jumlah = volume × harga_satuan
- ✅ **Rekapitulasi**: Auto-summary with percentages, PPN 11%, Grand Total

### Export
- ✅ Excel export (.xlsx) with 3 sheets (RAB, Volume, Rekapitulasi)
- ✅ PDF export with formatted tables and totals

### UI/UX
- ✅ Excel-like table design with editable cells
- ✅ Sidebar navigation (collapsible)
- ✅ Tab-based project detail (Volume, RAB, Rekapitulasi)
- ✅ Status badges, progress bars
- ✅ Modal forms for CRUD

## Tech Stack
- **Frontend**: React 19, Tailwind CSS, Axios, React Router 7, Lucide Icons
- **Backend**: FastAPI, SQLAlchemy 2.0 (sync), pymysql, PyJWT, Passlib bcrypt
- **Export**: openpyxl (Excel), reportlab (PDF)
- **Database**: MySQL/MariaDB (compatible with XAMPP)

## Database Tables (MySQL/MariaDB)
- `users` - User accounts
- `master_bahan` - Material price data
- `master_upah` - Labor price data
- `master_hsp` - Unit price work data
- `projects` - Project records
- `volume_calculations` - Volume per category (items stored as JSON column)
- `rab_calculations` - RAB per category (items stored as JSON column)

## API Endpoints
### Auth
- POST `/api/auth/login`, `/api/auth/register`
- GET `/api/auth/me`, `/api/auth/users`
- PUT `/api/auth/users/{id}/role`
- DELETE `/api/auth/users/{id}`

### Master Data
- GET/POST/PUT/DELETE `/api/master/{bahan|upah|hsp}`
- GET `/api/master/hsp/categories`

### Projects
- GET/POST/PUT/DELETE `/api/projects`
- GET `/api/projects/{id}`

### Calculations
- POST/GET/DELETE `/api/projects/{id}/volume`
- POST/GET/DELETE `/api/projects/{id}/rab`
- GET `/api/projects/{id}/rekapitulasi`

### Export
- GET `/api/projects/{id}/export/excel`
- GET `/api/projects/{id}/export/pdf`

## Testing Status (Iteration 1)
- ✅ Backend: 22/22 tests passing (100%)
- ✅ Frontend: All flows working (login, navigation, CRUD)
- ✅ Integration: Full E2E flow tested

## Default Credentials
- **Admin**: admin@rab.com / admin123

## Backlog (Future Enhancements)
### P1 (Important)
- [ ] AHSP detail (analisa harga satuan per item dengan breakdown bahan & upah)
- [ ] Kurva-S (S-Curve) untuk progress tracking
- [ ] Bobot Pekerjaan visualization (Pie chart)

### P2 (Nice to have)
- [ ] PDF customization (company logo, header)
- [ ] Import data from existing Excel files
- [ ] Project templates
- [ ] Activity logs / audit trail
- [ ] Multi-language (EN/ID)
- [ ] Dark mode
- [ ] Mobile responsive (currently desktop-optimized)

### P3 (Optional)
- [ ] Absensi Pekerja module
- [ ] CCO (Change Order) module
- [ ] Penawaran (Quotation) generator
- [ ] Email notifications
- [ ] Company logo upload
