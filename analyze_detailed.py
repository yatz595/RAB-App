import pyxlsb
import json

def analyze_detailed_sheets(file_path):
    """Get more detailed analysis of key sheets"""
    
    with pyxlsb.open_workbook(file_path) as wb:
        # Analyze DATA sheet
        print("=== SHEET: DATA (Detailed) ===")
        with wb.get_sheet("DATA") as sheet:
            for i, row in enumerate(sheet.rows()):
                if i >= 50:
                    break
                row_values = [cell.v if cell else None for cell in row]
                if any(v is not None for v in row_values):
                    print(f"Row {i+1}: {row_values}")
        
        print("\n=== SHEET: HITUNG VOLUME (Detailed) ===")
        with wb.get_sheet("HITUNG VOLUME") as sheet:
            for i, row in enumerate(sheet.rows()):
                if i >= 50:
                    break
                row_values = [cell.v if cell else None for cell in row]
                if any(v is not None for v in row_values):
                    print(f"Row {i+1}: {row_values}")
        
        print("\n=== SHEET: HITUNG RAB (Detailed) ===")
        with wb.get_sheet("HITUNG RAB") as sheet:
            for i, row in enumerate(sheet.rows()):
                if i >= 50:
                    break
                row_values = [cell.v if cell else None for cell in row]
                if any(v is not None for v in row_values):
                    print(f"Row {i+1}: {row_values}")
        
        print("\n=== SHEET: REKAPITULASI (Detailed) ===")
        with wb.get_sheet("REKAPITULASI") as sheet:
            for i, row in enumerate(sheet.rows()):
                if i >= 50:
                    break
                row_values = [cell.v if cell else None for cell in row]
                if any(v is not None for v in row_values):
                    print(f"Row {i+1}: {row_values}")

if __name__ == "__main__":
    analyze_detailed_sheets("/app/RAB_Otomatis_V2-2025.xlsb")
