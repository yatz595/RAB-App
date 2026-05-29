"""
SQLAlchemy ORM models for MySQL/MariaDB
Items in volume_calculations & rab_calculations are stored as JSON columns
"""
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(String(50), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    nama = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="viewer")
    created_at = Column(DateTime, default=datetime.utcnow)


class MasterBahanDB(Base):
    __tablename__ = "master_bahan"
    
    id = Column(String(50), primary_key=True)
    no = Column(Integer, nullable=False, index=True)
    nama = Column(String(500), nullable=False)
    satuan = Column(String(50), nullable=False)
    harga = Column(Float, nullable=False, default=0)
    keterangan = Column(Text, default="")


class MasterUpahDB(Base):
    __tablename__ = "master_upah"
    
    id = Column(String(50), primary_key=True)
    no = Column(Integer, nullable=False, index=True)
    kode = Column(String(50), default="")
    jabatan = Column(String(255), nullable=False)
    satuan = Column(String(50), nullable=False)
    harga = Column(Float, nullable=False, default=0)


class MasterHSPDB(Base):
    __tablename__ = "master_hsp"
    
    id = Column(String(50), primary_key=True)
    no = Column(Integer, nullable=False, index=True)
    kode = Column(String(100), nullable=False, index=True)
    jenis_pekerjaan = Column(Text, nullable=False)
    satuan = Column(String(50), nullable=False)
    harga = Column(Float, nullable=False, default=0)
    kategori = Column(String(255), nullable=False, index=True)


class ProjectDB(Base):
    __tablename__ = "projects"
    
    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), ForeignKey("users.id"), nullable=False, index=True)
    nama_proyek = Column(String(500), nullable=False)
    lokasi = Column(String(500), nullable=False)
    pemilik = Column(String(255), nullable=False)
    nilai_kontrak = Column(Float, default=0)
    tanggal_mulai = Column(String(50), default="")
    tanggal_selesai = Column(String(50), default="")
    status = Column(String(50), default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class VolumeCalculationDB(Base):
    __tablename__ = "volume_calculations"
    
    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    kategori = Column(String(255), nullable=False, index=True)
    items = Column(JSON, nullable=False, default=list)  # Stores list of items as JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RABCalculationDB(Base):
    __tablename__ = "rab_calculations"
    
    id = Column(String(50), primary_key=True)
    project_id = Column(String(50), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    kategori = Column(String(255), nullable=False, index=True)
    items = Column(JSON, nullable=False, default=list)  # Stores list of items as JSON
    subtotal = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
