"""
RAB Otomatis API - MySQL/MariaDB version (compatible with XAMPP)
"""
from fastapi import FastAPI, APIRouter, HTTPException, Depends, Security
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, func
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import io
import uuid

# Database
from database import get_db, init_db
from db_models import (
    UserDB, MasterBahanDB, MasterUpahDB, MasterHSPDB,
    ProjectDB, VolumeCalculationDB, RABCalculationDB
)

# Pydantic models
from models import (
    UserCreate, UserLogin, UserResponse,
    MasterBahanCreate, MasterUpahCreate, MasterHSPCreate,
    ProjectCreate,
    VolumeCalculationCreate,
    RABCalculationCreate
)

# Auth
from auth import (
    hash_password, 
    verify_password, 
    create_access_token, 
    get_current_user
)

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Create FastAPI app
app = FastAPI(title="RAB Otomatis API - MySQL Version")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")


# Auto-create tables on startup
@app.on_event("startup")
async def startup_event():
    init_db()


# =====================
# HELPER FUNCTIONS
# =====================

def model_to_dict(obj, exclude=None):
    """Convert SQLAlchemy model to dict"""
    exclude = exclude or []
    result = {}
    for c in obj.__table__.columns:
        if c.name not in exclude:
            val = getattr(obj, c.name)
            if isinstance(val, datetime):
                val = val.isoformat()
            result[c.name] = val
    return result


def gen_id():
    return str(uuid.uuid4())


# =====================
# HEALTH CHECK
# =====================
@api_router.get("/")
def root():
    return {"message": "RAB Otomatis API", "version": "2.0", "database": "MySQL"}


# =====================
# AUTH ROUTES
# =====================

@api_router.post("/auth/register", response_model=UserResponse)
def register(user_input: UserCreate, db: Session = Depends(get_db)):
    """Register new user - role forced to viewer/estimator for security"""
    existing = db.query(UserDB).filter(UserDB.email == user_input.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Security: restrict role on public registration
    role = user_input.role if user_input.role in ['viewer', 'estimator'] else 'viewer'
    
    new_user = UserDB(
        id=gen_id(),
        email=user_input.email,
        password=hash_password(user_input.password),
        nama=user_input.nama,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return UserResponse(
        id=new_user.id,
        email=new_user.email,
        nama=new_user.nama,
        role=new_user.role,
        created_at=new_user.created_at
    )


@api_router.post("/auth/login")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user, return JWT token"""
    user = db.query(UserDB).filter(UserDB.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token({
        "user_id": user.id,
        "email": user.email,
        "role": user.role
    })
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "nama": user.nama,
            "role": user.role
        }
    }


@api_router.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.id == current_user['user_id']).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return model_to_dict(user, exclude=['password'])


@api_router.get("/auth/users")
def get_all_users(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can view all users")
    users = db.query(UserDB).all()
    return [model_to_dict(u, exclude=['password']) for u in users]


@api_router.put("/auth/users/{user_id}/role")
def update_user_role(
    user_id: str,
    role_data: dict,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can update roles")
    
    new_role = role_data.get("role")
    if new_role not in ["admin", "project_manager", "estimator", "viewer"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.role = new_role
    db.commit()
    return {"message": "Role updated successfully"}


@api_router.delete("/auth/users/{user_id}")
def delete_user(
    user_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can delete users")
    if user_id == current_user["user_id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}


# =====================
# MASTER BAHAN
# =====================

@api_router.get("/master/bahan")
def get_master_bahan(
    search: Optional[str] = None,
    limit: int = 2000,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(MasterBahanDB)
    if search:
        query = query.filter(MasterBahanDB.nama.ilike(f"%{search}%"))
    items = query.order_by(MasterBahanDB.no).limit(limit).all()
    return [model_to_dict(i) for i in items]


@api_router.post("/master/bahan")
def create_master_bahan(
    bahan: MasterBahanCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create master data")
    
    last = db.query(MasterBahanDB).order_by(desc(MasterBahanDB.no)).first()
    next_no = (last.no + 1) if last else 1
    
    new_item = MasterBahanDB(id=gen_id(), no=next_no, **bahan.model_dump())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return model_to_dict(new_item)


@api_router.put("/master/bahan/{bahan_id}")
def update_master_bahan(
    bahan_id: str,
    bahan: MasterBahanCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can update master data")
    
    item = db.query(MasterBahanDB).filter(MasterBahanDB.id == bahan_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Bahan not found")
    
    for key, val in bahan.model_dump().items():
        setattr(item, key, val)
    db.commit()
    return {"message": "Bahan updated successfully"}


@api_router.delete("/master/bahan/{bahan_id}")
def delete_master_bahan(
    bahan_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can delete master data")
    
    item = db.query(MasterBahanDB).filter(MasterBahanDB.id == bahan_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Bahan not found")
    
    db.delete(item)
    db.commit()
    return {"message": "Bahan deleted successfully"}


# =====================
# MASTER UPAH
# =====================

@api_router.get("/master/upah")
def get_master_upah(
    search: Optional[str] = None,
    limit: int = 2000,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(MasterUpahDB)
    if search:
        query = query.filter(MasterUpahDB.jabatan.ilike(f"%{search}%"))
    items = query.order_by(MasterUpahDB.no).limit(limit).all()
    return [model_to_dict(i) for i in items]


@api_router.post("/master/upah")
def create_master_upah(
    upah: MasterUpahCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create master data")
    
    last = db.query(MasterUpahDB).order_by(desc(MasterUpahDB.no)).first()
    next_no = (last.no + 1) if last else 1
    
    new_item = MasterUpahDB(id=gen_id(), no=next_no, **upah.model_dump())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return model_to_dict(new_item)


@api_router.put("/master/upah/{upah_id}")
def update_master_upah(
    upah_id: str,
    upah: MasterUpahCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can update master data")
    
    item = db.query(MasterUpahDB).filter(MasterUpahDB.id == upah_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Upah not found")
    
    for key, val in upah.model_dump().items():
        setattr(item, key, val)
    db.commit()
    return {"message": "Upah updated successfully"}


@api_router.delete("/master/upah/{upah_id}")
def delete_master_upah(
    upah_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can delete master data")
    
    item = db.query(MasterUpahDB).filter(MasterUpahDB.id == upah_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Upah not found")
    
    db.delete(item)
    db.commit()
    return {"message": "Upah deleted successfully"}


# =====================
# MASTER HSP
# =====================

@api_router.get("/master/hsp")
def get_master_hsp(
    search: Optional[str] = None,
    kategori: Optional[str] = None,
    limit: int = 2000,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(MasterHSPDB)
    if search:
        query = query.filter(or_(
            MasterHSPDB.jenis_pekerjaan.ilike(f"%{search}%"),
            MasterHSPDB.kode.ilike(f"%{search}%")
        ))
    if kategori:
        query = query.filter(MasterHSPDB.kategori == kategori)
    items = query.order_by(MasterHSPDB.no).limit(limit).all()
    return [model_to_dict(i) for i in items]


@api_router.get("/master/hsp/categories")
def get_hsp_categories(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    categories = db.query(MasterHSPDB.kategori).distinct().all()
    cat_list = sorted([c[0] for c in categories if c[0]])
    return {"categories": cat_list}


@api_router.post("/master/hsp")
def create_master_hsp(
    hsp: MasterHSPCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create master data")
    
    last = db.query(MasterHSPDB).order_by(desc(MasterHSPDB.no)).first()
    next_no = (last.no + 1) if last else 1
    
    new_item = MasterHSPDB(id=gen_id(), no=next_no, **hsp.model_dump())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return model_to_dict(new_item)


@api_router.put("/master/hsp/{hsp_id}")
def update_master_hsp(
    hsp_id: str,
    hsp: MasterHSPCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can update master data")
    
    item = db.query(MasterHSPDB).filter(MasterHSPDB.id == hsp_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="HSP not found")
    
    for key, val in hsp.model_dump().items():
        setattr(item, key, val)
    db.commit()
    return {"message": "HSP updated successfully"}


@api_router.delete("/master/hsp/{hsp_id}")
def delete_master_hsp(
    hsp_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Only admin can delete master data")
    
    item = db.query(MasterHSPDB).filter(MasterHSPDB.id == hsp_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="HSP not found")
    
    db.delete(item)
    db.commit()
    return {"message": "HSP deleted successfully"}


# =====================
# PROJECTS
# =====================

@api_router.get("/projects")
def get_projects(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(ProjectDB)
    if current_user.get("role") != "admin":
        query = query.filter(ProjectDB.user_id == current_user["user_id"])
    projects = query.order_by(desc(ProjectDB.created_at)).all()
    return [model_to_dict(p) for p in projects]


@api_router.post("/projects")
def create_project(
    project: ProjectCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role") == "viewer":
        raise HTTPException(status_code=403, detail="Viewer cannot create projects")
    
    new_project = ProjectDB(
        id=gen_id(),
        user_id=current_user["user_id"],
        **project.model_dump()
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return model_to_dict(new_project)


@api_router.get("/projects/{project_id}")
def get_project(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return model_to_dict(project)


@api_router.put("/projects/{project_id}")
def update_project(
    project_id: str,
    project_update: ProjectCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    for key, val in project_update.model_dump().items():
        setattr(project, key, val)
    project.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "Project updated successfully"}


@api_router.delete("/projects/{project_id}")
def delete_project(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    db.delete(project)  # CASCADE will delete related volumes and rabs
    db.commit()
    return {"message": "Project deleted successfully"}


# =====================
# VOLUME CALCULATIONS
# =====================

@api_router.post("/projects/{project_id}/volume")
def save_volume_calculation(
    project_id: str,
    volume_data: VolumeCalculationCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") == "viewer":
        raise HTTPException(status_code=403, detail="Viewer cannot edit data")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Convert items to dict for JSON storage
    items_dict = [item.model_dump() for item in volume_data.items]
    
    # Check if existing
    existing = db.query(VolumeCalculationDB).filter(
        VolumeCalculationDB.project_id == project_id,
        VolumeCalculationDB.kategori == volume_data.kategori
    ).first()
    
    if existing:
        existing.items = items_dict
        existing.updated_at = datetime.utcnow()
        db.commit()
        return {"message": "Volume calculation updated", "id": existing.id}
    else:
        new_vol = VolumeCalculationDB(
            id=gen_id(),
            project_id=project_id,
            kategori=volume_data.kategori,
            items=items_dict
        )
        db.add(new_vol)
        db.commit()
        return {"message": "Volume calculation saved", "id": new_vol.id}


@api_router.get("/projects/{project_id}/volume")
def get_volume_calculations(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    volumes = db.query(VolumeCalculationDB).filter(VolumeCalculationDB.project_id == project_id).all()
    return [model_to_dict(v) for v in volumes]


@api_router.delete("/projects/{project_id}/volume/{volume_id}")
def delete_volume_calculation(
    project_id: str,
    volume_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") == "viewer":
        raise HTTPException(status_code=403, detail="Viewer cannot delete data")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    vol = db.query(VolumeCalculationDB).filter(VolumeCalculationDB.id == volume_id).first()
    if vol:
        db.delete(vol)
        db.commit()
    return {"message": "Volume calculation deleted"}


# =====================
# RAB CALCULATIONS
# =====================

@api_router.post("/projects/{project_id}/rab")
def save_rab_calculation(
    project_id: str,
    rab_data: RABCalculationCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") == "viewer":
        raise HTTPException(status_code=403, detail="Viewer cannot edit data")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    items_dict = [item.model_dump() for item in rab_data.items]
    subtotal = sum(item.get('jumlah_harga', 0) for item in items_dict)
    
    existing = db.query(RABCalculationDB).filter(
        RABCalculationDB.project_id == project_id,
        RABCalculationDB.kategori == rab_data.kategori
    ).first()
    
    if existing:
        existing.items = items_dict
        existing.subtotal = subtotal
        existing.updated_at = datetime.utcnow()
        db.commit()
        return {"message": "RAB updated", "id": existing.id}
    else:
        new_rab = RABCalculationDB(
            id=gen_id(),
            project_id=project_id,
            kategori=rab_data.kategori,
            items=items_dict,
            subtotal=subtotal
        )
        db.add(new_rab)
        db.commit()
        return {"message": "RAB saved", "id": new_rab.id}


@api_router.get("/projects/{project_id}/rab")
def get_rab_calculations(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    rabs = db.query(RABCalculationDB).filter(RABCalculationDB.project_id == project_id).all()
    return [model_to_dict(r) for r in rabs]


@api_router.delete("/projects/{project_id}/rab/{rab_id}")
def delete_rab_calculation(
    project_id: str,
    rab_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") == "viewer":
        raise HTTPException(status_code=403, detail="Viewer cannot delete data")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    rab = db.query(RABCalculationDB).filter(RABCalculationDB.id == rab_id).first()
    if rab:
        db.delete(rab)
        db.commit()
    return {"message": "RAB deleted"}


# =====================
# REKAPITULASI
# =====================

@api_router.get("/projects/{project_id}/rekapitulasi")
def get_rekapitulasi(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    rabs = db.query(RABCalculationDB).filter(RABCalculationDB.project_id == project_id).all()
    
    if not rabs:
        return {
            "project_id": project_id,
            "project_name": project.nama_proyek,
            "items": [],
            "total": 0,
            "ppn": 0,
            "grand_total": 0
        }
    
    items = []
    total = 0
    for rab in rabs:
        subtotal = rab.subtotal or 0
        total += subtotal
        items.append({
            "kategori": rab.kategori,
            "subtotal": subtotal
        })
    
    for item in items:
        item["persentase"] = round((item["subtotal"] / total * 100), 2) if total > 0 else 0
    
    ppn = total * 0.11
    grand_total = total + ppn
    
    return {
        "project_id": project_id,
        "project_name": project.nama_proyek,
        "items": items,
        "total": total,
        "ppn": ppn,
        "grand_total": grand_total
    }


# =====================
# EXPORT - EXCEL
# =====================

@api_router.get("/projects/{project_id}/export/excel")
def export_to_excel(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    wb = Workbook()
    ws = wb.active
    ws.title = "RAB"
    
    header_font = Font(bold=True, size=11, color="FFFFFF")
    header_fill = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
    cat_font = Font(bold=True, size=11)
    cat_fill = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
    border = Border(left=Side('thin'), right=Side('thin'), top=Side('thin'), bottom=Side('thin'))
    center = Alignment(horizontal="center", vertical="center")
    
    ws['A1'] = "RENCANA ANGGARAN BIAYA (RAB)"
    ws['A1'].font = Font(bold=True, size=14)
    ws.merge_cells('A1:H1')
    ws['A1'].alignment = center
    
    ws['A3'] = "Nama Proyek"
    ws['B3'] = f": {project.nama_proyek}"
    ws['A4'] = "Lokasi"
    ws['B4'] = f": {project.lokasi}"
    ws['A5'] = "Pemilik"
    ws['B5'] = f": {project.pemilik}"
    
    rabs = db.query(RABCalculationDB).filter(RABCalculationDB.project_id == project_id).all()
    
    row = 7
    grand_total = 0
    
    for rab in rabs:
        ws.cell(row=row, column=1, value=rab.kategori)
        ws.cell(row=row, column=1).font = cat_font
        ws.cell(row=row, column=1).fill = cat_fill
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
        row += 1
        
        headers = ['No', 'Item Pekerjaan', 'Uraian', 'Kode', 'Satuan', 'Volume', 'Harga Satuan (Rp)', 'Jumlah (Rp)']
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center
            cell.border = border
        row += 1
        
        for item in (rab.items or []):
            ws.cell(row=row, column=1, value=item.get('no', 0))
            ws.cell(row=row, column=2, value=item.get('item_pekerjaan', ''))
            ws.cell(row=row, column=3, value=item.get('uraian', ''))
            ws.cell(row=row, column=4, value=item.get('kode_analisa', ''))
            ws.cell(row=row, column=5, value=item.get('satuan', ''))
            ws.cell(row=row, column=6, value=item.get('volume', 0))
            ws.cell(row=row, column=7, value=item.get('harga_satuan', 0))
            ws.cell(row=row, column=8, value=item.get('jumlah_harga', 0))
            for col in range(1, 9):
                ws.cell(row=row, column=col).border = border
            row += 1
        
        subtotal = rab.subtotal or 0
        grand_total += subtotal
        ws.cell(row=row, column=7, value="Subtotal:")
        ws.cell(row=row, column=7).font = Font(bold=True)
        ws.cell(row=row, column=7).alignment = Alignment(horizontal="right")
        ws.cell(row=row, column=8, value=subtotal)
        ws.cell(row=row, column=8).font = Font(bold=True)
        row += 2
    
    ws.cell(row=row, column=7, value="TOTAL:")
    ws.cell(row=row, column=7).font = Font(bold=True, size=12)
    ws.cell(row=row, column=8, value=grand_total)
    ws.cell(row=row, column=8).font = Font(bold=True, size=12)
    row += 1
    
    ppn = grand_total * 0.11
    ws.cell(row=row, column=7, value="PPN 11%:")
    ws.cell(row=row, column=7).font = Font(bold=True)
    ws.cell(row=row, column=8, value=ppn)
    row += 1
    
    ws.cell(row=row, column=7, value="GRAND TOTAL:")
    ws.cell(row=row, column=7).font = Font(bold=True, size=12)
    ws.cell(row=row, column=8, value=grand_total + ppn)
    ws.cell(row=row, column=8).font = Font(bold=True, size=12)
    
    for col, width in {'A': 5, 'B': 30, 'C': 40, 'D': 14, 'E': 10, 'F': 12, 'G': 18, 'H': 18}.items():
        ws.column_dimensions[col].width = width
    
    # Sheet Volume
    ws2 = wb.create_sheet("Volume")
    ws2['A1'] = "PERHITUNGAN VOLUME PEKERJAAN"
    ws2['A1'].font = Font(bold=True, size=14)
    ws2.merge_cells('A1:H1')
    ws2['A1'].alignment = center
    
    volumes = db.query(VolumeCalculationDB).filter(VolumeCalculationDB.project_id == project_id).all()
    
    row = 3
    for vol in volumes:
        ws2.cell(row=row, column=1, value=vol.kategori)
        ws2.cell(row=row, column=1).font = cat_font
        ws2.cell(row=row, column=1).fill = cat_fill
        ws2.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
        row += 1
        
        headers = ['Item Pekerjaan', 'Panjang', 'Lebar', 'Tinggi', 'Jumlah', 'Satuan', 'Volume', 'Keterangan']
        for col, header in enumerate(headers, start=1):
            cell = ws2.cell(row=row, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center
        row += 1
        
        for item in (vol.items or []):
            ws2.cell(row=row, column=1, value=item.get('item_pekerjaan', ''))
            ws2.cell(row=row, column=2, value=item.get('panjang', 0))
            ws2.cell(row=row, column=3, value=item.get('lebar', 0))
            ws2.cell(row=row, column=4, value=item.get('tinggi', 0))
            ws2.cell(row=row, column=5, value=item.get('jumlah', 0))
            ws2.cell(row=row, column=6, value=item.get('satuan', ''))
            ws2.cell(row=row, column=7, value=item.get('volume', 0))
            ws2.cell(row=row, column=8, value=item.get('keterangan', ''))
            row += 1
        row += 1
    
    for col, width in {'A': 30, 'B': 12, 'C': 12, 'D': 12, 'E': 12, 'F': 10, 'G': 14, 'H': 20}.items():
        ws2.column_dimensions[col].width = width
    
    # Sheet Rekapitulasi
    ws3 = wb.create_sheet("Rekapitulasi")
    ws3['A1'] = "REKAPITULASI"
    ws3['A1'].font = Font(bold=True, size=14)
    ws3.merge_cells('A1:D1')
    ws3['A1'].alignment = center
    
    for col, header in enumerate(['No', 'Uraian Pekerjaan', 'Jumlah Harga (Rp)', 'Persentase (%)'], start=1):
        ws3.cell(row=3, column=col, value=header).font = header_font
        ws3.cell(row=3, column=col).fill = header_fill
        ws3.cell(row=3, column=col).alignment = center
    
    row = 4
    for i, rab in enumerate(rabs, start=1):
        subtotal = rab.subtotal or 0
        percentage = (subtotal / grand_total * 100) if grand_total > 0 else 0
        ws3.cell(row=row, column=1, value=i)
        ws3.cell(row=row, column=2, value=rab.kategori)
        ws3.cell(row=row, column=3, value=subtotal)
        ws3.cell(row=row, column=4, value=round(percentage, 2))
        row += 1
    
    ws3.cell(row=row, column=2, value="TOTAL").font = Font(bold=True)
    ws3.cell(row=row, column=3, value=grand_total).font = Font(bold=True)
    row += 1
    ws3.cell(row=row, column=2, value="PPN 11%")
    ws3.cell(row=row, column=3, value=ppn)
    row += 1
    ws3.cell(row=row, column=2, value="GRAND TOTAL").font = Font(bold=True, size=12)
    ws3.cell(row=row, column=3, value=grand_total + ppn).font = Font(bold=True, size=12)
    
    for col, width in {'A': 6, 'B': 40, 'C': 20, 'D': 15}.items():
        ws3.column_dimensions[col].width = width
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    filename = f"RAB_{project.nama_proyek.replace(' ', '_')}.xlsx"
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# =====================
# EXPORT - PDF
# =====================

@api_router.get("/projects/{project_id}/export/pdf")
def export_to_pdf(
    project_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if current_user.get("role") != "admin" and project.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4),
                            rightMargin=1*cm, leftMargin=1*cm,
                            topMargin=1*cm, bottomMargin=1*cm)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER, spaceAfter=12)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=10, alignment=TA_LEFT)
    
    elements = []
    elements.append(Paragraph("RENCANA ANGGARAN BIAYA (RAB)", title_style))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(f"<b>Nama Proyek:</b> {project.nama_proyek}", subtitle_style))
    elements.append(Paragraph(f"<b>Lokasi:</b> {project.lokasi}", subtitle_style))
    elements.append(Paragraph(f"<b>Pemilik:</b> {project.pemilik}", subtitle_style))
    elements.append(Spacer(1, 0.5*cm))
    
    rabs = db.query(RABCalculationDB).filter(RABCalculationDB.project_id == project_id).all()
    grand_total = 0
    
    for rab in rabs:
        cat_style = ParagraphStyle('Cat', parent=styles['Heading3'], fontSize=11, textColor=colors.HexColor('#1E40AF'))
        elements.append(Paragraph(f"<b>{rab.kategori}</b>", cat_style))
        
        table_data = [['No', 'Item Pekerjaan', 'Kode', 'Sat', 'Volume', 'Harga Satuan', 'Jumlah']]
        for item in (rab.items or []):
            table_data.append([
                str(item.get('no', '')),
                item.get('item_pekerjaan', '')[:40],
                item.get('kode_analisa', ''),
                item.get('satuan', ''),
                f"{item.get('volume', 0):.2f}",
                f"Rp {item.get('harga_satuan', 0):,.0f}",
                f"Rp {item.get('jumlah_harga', 0):,.0f}"
            ])
        
        subtotal = rab.subtotal or 0
        grand_total += subtotal
        table_data.append(['', '', '', '', '', 'Subtotal:', f"Rp {subtotal:,.0f}"])
        
        t = Table(table_data, colWidths=[1*cm, 7*cm, 2.5*cm, 1.5*cm, 2*cm, 3.5*cm, 3.5*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E40AF')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (4, 1), (6, -1), 'RIGHT'),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('FONTNAME', (-2, -1), (-1, -1), 'Helvetica-Bold'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 0.3*cm))
    
    ppn = grand_total * 0.11
    final_data = [
        ['', '', '', '', '', 'TOTAL:', f"Rp {grand_total:,.0f}"],
        ['', '', '', '', '', 'PPN 11%:', f"Rp {ppn:,.0f}"],
        ['', '', '', '', '', 'GRAND TOTAL:', f"Rp {grand_total + ppn:,.0f}"],
    ]
    final_table = Table(final_data, colWidths=[1*cm, 7*cm, 2.5*cm, 1.5*cm, 2*cm, 3.5*cm, 3.5*cm])
    final_table.setStyle(TableStyle([
        ('FONTNAME', (-2, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (-2, 0), (-1, -1), 10),
        ('ALIGN', (-2, 0), (-1, -1), 'RIGHT'),
        ('BACKGROUND', (-2, -1), (-1, -1), colors.HexColor('#FEF3C7')),
    ]))
    elements.append(final_table)
    
    doc.build(elements)
    output.seek(0)
    
    filename = f"RAB_{project.nama_proyek.replace(' ', '_')}.pdf"
    return StreamingResponse(
        output,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# =====================
# APP SETUP
# =====================
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
