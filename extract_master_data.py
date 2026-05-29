import pyxlsb
import json

def extract_master_bahan(wb):
    """Extract master data bahan from BAHAN sheet"""
    bahan_list = []
    
    with wb.get_sheet("BAHAN") as sheet:
        row_num = 0
        for row in sheet.rows():
            row_num += 1
            if row_num <= 4:  # Skip header rows
                continue
                
            row_values = [cell.v if cell else None for cell in row]
            
            # Check if row has data (No, Nama, Satuan, Harga)
            if row_values[4] is not None and isinstance(row_values[4], (int, float)):
                no = row_values[4]
                nama = row_values[5] if len(row_values) > 5 else None
                satuan = row_values[9] if len(row_values) > 9 else None
                harga = row_values[10] if len(row_values) > 10 else None
                keterangan = row_values[11] if len(row_values) > 11 else None
                
                if nama and satuan and harga:
                    bahan_list.append({
                        "no": int(no),
                        "nama": str(nama).strip(),
                        "satuan": str(satuan).strip(),
                        "harga": float(harga),
                        "keterangan": str(keterangan).strip() if keterangan else ""
                    })
            
            if row_num > 500:  # Safety limit
                break
    
    return bahan_list

def extract_master_upah(wb):
    """Extract master data upah from UPAH sheet"""
    upah_list = []
    
    with wb.get_sheet("UPAH") as sheet:
        row_num = 0
        for row in sheet.rows():
            row_num += 1
            if row_num <= 4:  # Skip header rows
                continue
                
            row_values = [cell.v if cell else None for cell in row]
            
            # Based on debug output: no=col[4], jabatan=col[6], satuan=col[11], harga=col[13]
            if len(row_values) > 13:
                no = row_values[4]
                jabatan = row_values[6]
                kode = row_values[10]  # Added kode column
                satuan = row_values[11]
                harga = row_values[13]  # Changed from col 10 to col 13
                
                if no and isinstance(no, (int, float)) and jabatan and satuan and harga:
                    if isinstance(harga, (int, float)):
                        upah_list.append({
                            "no": int(no),
                            "kode": str(kode).strip() if kode else "",
                            "jabatan": str(jabatan).strip(),
                            "satuan": str(satuan).strip(),
                            "harga": float(harga)
                        })
            
            if row_num > 200:  # Safety limit
                break
    
    return upah_list

def extract_master_hsp(wb):
    """Extract Harga Satuan Pekerjaan from HSP sheet"""
    hsp_list = []
    current_category = None
    
    with wb.get_sheet("HSP") as sheet:
        row_num = 0
        for row in sheet.rows():
            row_num += 1
            if row_num <= 4:  # Skip header rows
                continue
                
            row_values = [cell.v if cell else None for cell in row]
            
            # Check if this is a category header (has kode but no no)
            if row_values[5] is not None and row_values[4] is None:
                kode = str(row_values[5]).strip() if row_values[5] else None
                nama = str(row_values[6]).strip() if len(row_values) > 6 and row_values[6] else None
                if kode and nama and not isinstance(row_values[4], (int, float)):
                    current_category = {
                        "kode": kode,
                        "nama": nama
                    }
            
            # Check if this is a work item (has no, kode, and jenis)
            if row_values[4] is not None and isinstance(row_values[4], (int, float)):
                no = row_values[4]
                kode = row_values[6] if len(row_values) > 6 else None
                jenis = row_values[7] if len(row_values) > 7 else None
                satuan = row_values[8] if len(row_values) > 8 else None
                harga = row_values[9] if len(row_values) > 9 else None
                
                # Validate harga is a valid number
                if kode and jenis and satuan and harga:
                    try:
                        harga_float = float(harga)
                        hsp_list.append({
                            "no": int(no),
                            "kode": str(kode).strip(),
                            "jenis_pekerjaan": str(jenis).strip(),
                            "satuan": str(satuan).strip(),
                            "harga": harga_float,
                            "kategori": current_category["nama"] if current_category else "Umum"
                        })
                    except (ValueError, TypeError):
                        # Skip if harga cannot be converted to float
                        pass
            
            if row_num > 1000:  # Safety limit
                break
    
    return hsp_list

def extract_all_data():
    """Extract all master data from Excel"""
    file_path = "/app/RAB_Otomatis_V2-2025.xlsb"
    
    print("Opening Excel file...")
    with pyxlsb.open_workbook(file_path) as wb:
        print("\nExtracting BAHAN data...")
        bahan = extract_master_bahan(wb)
        print(f"Found {len(bahan)} bahan items")
        
        print("\nExtracting UPAH data...")
        upah = extract_master_upah(wb)
        print(f"Found {len(upah)} upah items")
        
        print("\nExtracting HSP data...")
        hsp = extract_master_hsp(wb)
        print(f"Found {len(hsp)} HSP items")
    
    # Save to JSON files
    print("\nSaving to JSON files...")
    
    with open("/app/data_bahan.json", "w", encoding="utf-8") as f:
        json.dump(bahan, f, ensure_ascii=False, indent=2)
    
    with open("/app/data_upah.json", "w", encoding="utf-8") as f:
        json.dump(upah, f, ensure_ascii=False, indent=2)
    
    with open("/app/data_hsp.json", "w", encoding="utf-8") as f:
        json.dump(hsp, f, ensure_ascii=False, indent=2)
    
    print("\n=== EXTRACTION COMPLETE ===")
    print(f"Bahan: {len(bahan)} items saved to data_bahan.json")
    print(f"Upah: {len(upah)} items saved to data_upah.json")
    print(f"HSP: {len(hsp)} items saved to data_hsp.json")
    
    # Print samples
    print("\n=== SAMPLE DATA ===")
    print("\nBahan (first 3):")
    for item in bahan[:3]:
        print(f"  {item}")
    
    print("\nUpah (first 3):")
    for item in upah[:3]:
        print(f"  {item}")
    
    print("\nHSP (first 5):")
    for item in hsp[:5]:
        print(f"  {item}")

if __name__ == "__main__":
    extract_all_data()
