# Test Credentials

## Admin User (Default Seeded)
- **Email:** admin@rab.com
- **Password:** admin123
- **Role:** admin
- **Database:** MySQL (rab_otomatis)

## Database (XAMPP MySQL)
- **Connection**: `mysql+pymysql://root:@localhost:3306/rab_otomatis?charset=utf8mb4`
- **Database**: `rab_otomatis`
- **Tables**: users, master_bahan, master_upah, master_hsp, projects, volume_calculations, rab_calculations

## Test Environment (Container - MariaDB)
- **Connection**: `mysql+pymysql://rabuser:rabpass@localhost:3306/rab_otomatis?charset=utf8mb4`
- **User**: rabuser / rabpass

## Roles & Permissions

| Role | Master Data | Projects | Volume/RAB | User Management |
|------|------------|----------|------------|-----------------|
| admin | Full | Full | Full | Full |
| project_manager | Read | Create/Edit Own | Full Own | None |
| estimator | Read | Read | Full | None |
| viewer | Read | Read | Read | None |

## Authentication
- JWT-based authentication
- Token stored in localStorage as `rab_token`
- Token expiry: 7 days
- Public registration only allows viewer/estimator role (security)
