from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime
import uuid

# User Models
class UserBase(BaseModel):
    email: EmailStr
    nama: str
    role: str = "viewer"  # admin, project_manager, estimator, viewer

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserResponse(UserBase):
    id: str
    created_at: datetime

# Master Data Models
class MasterBahan(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    no: int
    nama: str
    satuan: str
    harga: float
    keterangan: str = ""

class MasterBahanCreate(BaseModel):
    nama: str
    satuan: str
    harga: float
    keterangan: str = ""

class MasterUpah(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    no: int
    kode: str
    jabatan: str
    satuan: str
    harga: float

class MasterUpahCreate(BaseModel):
    kode: str
    jabatan: str
    satuan: str
    harga: float

class MasterHSP(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    no: int
    kode: str
    jenis_pekerjaan: str
    satuan: str
    harga: float
    kategori: str

class MasterHSPCreate(BaseModel):
    kode: str
    jenis_pekerjaan: str
    satuan: str
    harga: float
    kategori: str

# Project Models
class ProjectBase(BaseModel):
    nama_proyek: str
    lokasi: str
    pemilik: str
    nilai_kontrak: Optional[float] = 0
    tanggal_mulai: Optional[str] = None
    tanggal_selesai: Optional[str] = None
    status: str = "draft"  # draft, active, completed

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Volume Calculation Models
class VolumeItem(BaseModel):
    item_pekerjaan: str
    panjang: float = 0
    lebar: float = 0
    tinggi: float = 0
    jumlah: float = 0
    satuan: str
    volume: float = 0
    keterangan: str = ""

class VolumeCalculation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    kategori: str
    items: List[VolumeItem]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class VolumeCalculationCreate(BaseModel):
    kategori: str
    items: List[VolumeItem]

# RAB Calculation Models
class RABItem(BaseModel):
    no: int
    item_pekerjaan: str
    uraian: str
    kode_analisa: str
    satuan: str
    volume: float
    harga_satuan: float
    jumlah_harga: float

class RABCalculation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    kategori: str
    items: List[RABItem]
    subtotal: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class RABCalculationCreate(BaseModel):
    kategori: str
    items: List[RABItem]

# Rekapitulasi Models
class RekapitulasiItem(BaseModel):
    kategori: str
    subtotal: float
    persentase: float

class Rekapitulasi(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    items: List[RekapitulasiItem]
    total: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
