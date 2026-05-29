"""
Seed master data from JSON files into MySQL database
Run: python seed_data.py
"""
import json
import sys
import uuid
from pathlib import Path
from sqlalchemy.orm import Session
from database import engine, SessionLocal, init_db
from db_models import (
    UserDB, MasterBahanDB, MasterUpahDB, MasterHSPDB
)
from auth import hash_password


def seed_master_data():
    """Seed master data from JSON files"""
    
    # Create tables if not exists
    print("Creating database tables...")
    init_db()
    
    db: Session = SessionLocal()
    
    try:
        print("\nStarting data seeding...")
        
        # === Seed Bahan ===
        print("\nSeeding Master Bahan...")
        data_path = Path(__file__).parent.parent / 'data_bahan.json'
        if not data_path.exists():
            # Try same folder
            data_path = Path(__file__).parent / 'data_bahan.json'
        
        with open(data_path, 'r', encoding='utf-8') as f:
            bahan_data = json.load(f)
        
        # Clear existing data
        db.query(MasterBahanDB).delete()
        db.commit()
        
        # Bulk insert
        bahan_objects = [
            MasterBahanDB(
                id=str(uuid.uuid4()),
                no=idx + 1,
                nama=item['nama'],
                satuan=item['satuan'],
                harga=item['harga'],
                keterangan=item.get('keterangan', '')
            )
            for idx, item in enumerate(bahan_data)
        ]
        db.bulk_save_objects(bahan_objects)
        db.commit()
        print(f"  Seeded {len(bahan_data)} bahan items")
        
        # === Seed Upah ===
        print("\nSeeding Master Upah...")
        data_path = Path(__file__).parent.parent / 'data_upah.json'
        if not data_path.exists():
            data_path = Path(__file__).parent / 'data_upah.json'
        
        with open(data_path, 'r', encoding='utf-8') as f:
            upah_data = json.load(f)
        
        db.query(MasterUpahDB).delete()
        db.commit()
        
        upah_objects = [
            MasterUpahDB(
                id=str(uuid.uuid4()),
                no=idx + 1,
                kode=item.get('kode', ''),
                jabatan=item['jabatan'],
                satuan=item['satuan'],
                harga=item['harga']
            )
            for idx, item in enumerate(upah_data)
        ]
        db.bulk_save_objects(upah_objects)
        db.commit()
        print(f"  Seeded {len(upah_data)} upah items")
        
        # === Seed HSP ===
        print("\nSeeding Master HSP...")
        data_path = Path(__file__).parent.parent / 'data_hsp.json'
        if not data_path.exists():
            data_path = Path(__file__).parent / 'data_hsp.json'
        
        with open(data_path, 'r', encoding='utf-8') as f:
            hsp_data = json.load(f)
        
        db.query(MasterHSPDB).delete()
        db.commit()
        
        hsp_objects = [
            MasterHSPDB(
                id=str(uuid.uuid4()),
                no=idx + 1,
                kode=item['kode'],
                jenis_pekerjaan=item['jenis_pekerjaan'],
                satuan=item['satuan'],
                harga=item['harga'],
                kategori=item['kategori']
            )
            for idx, item in enumerate(hsp_data)
        ]
        db.bulk_save_objects(hsp_objects)
        db.commit()
        print(f"  Seeded {len(hsp_data)} HSP items")
        
        # === Create Default Admin ===
        print("\nCreating default admin user...")
        existing_admin = db.query(UserDB).filter(UserDB.email == "admin@rab.com").first()
        if not existing_admin:
            admin = UserDB(
                id="admin-001",
                email="admin@rab.com",
                password=hash_password("admin123"),
                nama="Administrator",
                role="admin"
            )
            db.add(admin)
            db.commit()
            print("  Admin user created: admin@rab.com / admin123")
        else:
            print("  Admin user already exists")
        
        print("\n=== SEEDING COMPLETE ===")
        
    except Exception as e:
        db.rollback()
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_master_data()
