import pyxlsb
import json

def analyze_xlsb(file_path):
    """Analyze .xlsb file structure and content"""
    analysis = {
        "sheets": [],
        "data_preview": {}
    }
    
    try:
        with pyxlsb.open_workbook(file_path) as wb:
            # Get all sheet names
            sheet_names = wb.sheets
            analysis["sheets"] = sheet_names
            
            print(f"Found {len(sheet_names)} sheets:")
            for sheet_name in sheet_names:
                print(f"  - {sheet_name}")
            
            # Analyze first few sheets
            for sheet_name in sheet_names[:5]:  # Limit to first 5 sheets
                print(f"\n=== Analyzing Sheet: {sheet_name} ===")
                
                with wb.get_sheet(sheet_name) as sheet:
                    rows_data = []
                    row_count = 0
                    
                    for row in sheet.rows():
                        if row_count >= 20:  # Limit to first 20 rows
                            break
                        
                        row_values = [cell.v if cell else None for cell in row]
                        rows_data.append(row_values)
                        row_count += 1
                    
                    analysis["data_preview"][sheet_name] = rows_data
                    
                    # Print preview
                    print(f"Rows in sheet: {row_count}+")
                    print("First few rows:")
                    for i, row in enumerate(rows_data[:10]):
                        print(f"  Row {i+1}: {row}")
        
        return analysis
    
    except Exception as e:
        print(f"Error analyzing file: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = analyze_xlsb("/app/RAB_Otomatis_V2-2025.xlsb")
    
    if result:
        print("\n\n=== SUMMARY ===")
        print(f"Total sheets: {len(result['sheets'])}")
        print(f"Sheet names: {', '.join(result['sheets'])}")
