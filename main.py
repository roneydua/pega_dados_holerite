import pdfplumber
import pandas as pd
import os
import re

def extract_payroll_data(file_path):
    """
    Extracts specific fields from a payroll PDF file.
    """
    data = {
        "file_name": os.path.basename(file_path),
        "competence": None,
        "base_salary": None
    }
    
    # Fallback competence from filename (e.g., 19854_10_2020.pdf -> 10/2020)
    file_name = os.path.basename(file_path)
    fn_match = re.search(r'_(\d{1,2})_(\d{4})', file_name)
    if fn_match:
        data["competence"] = f"{fn_match.group(1).zfill(2)}/{fn_match.group(2)}"

    with pdfplumber.open(file_path) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        if text:
            # Improved competence extraction
            # Look for 'Competência' followed by MM/YYYY or M/YYYY
            comp_label_match = re.search(r'Competência\s+.*?\s*(\d{1,2}/\d{4})', text, re.IGNORECASE | re.DOTALL)
            if comp_label_match:
                data["competence"] = comp_label_match.group(1)
            else:
                competence_matches = re.findall(r'\b([01]?\d)/(20\d{2})\b', text)
                if competence_matches:
                    for m, y in competence_matches:
                        if y != "2019": # Avoid common law references if possible
                            data["competence"] = f"{m.zfill(2)}/{y}"
                            break
            
            # Extracting base salary using regex from the text
            # Pattern: 1 SALARIO BASE DO MES [quantity] [value]
            salary_match = re.search(r'1\s+SALARIO\s+BASE\s+DO\s+MES\s+[\d,.]+\s+([\d,.]+)', text)
            if salary_match:
                value_str = salary_match.group(1).replace('.', '').replace(',', '.')
                data["base_salary"] = float(value_str)
            else:
                # Try table extraction as fallback
                tables = first_page.extract_tables()
                for table in tables:
                    for row in table:
                        if row and len(row) >= 4 and row[1] and 'SALARIO BASE DO MES' in row[1]:
                            value_str = row[3].replace('.', '').replace(',', '.')
                            try:
                                data["base_salary"] = float(value_str)
                                break
                            except ValueError:
                                continue
                    if data["base_salary"]: break
                    
    return data

def process_directory(directory_path):
    """
    Iterates through a directory of PDFs and exports to CSV.
    """
    payroll_list = []
    
    for file_name in os.listdir(directory_path):
        if file_name.endswith(".pdf"):
            file_path = os.path.join(directory_path, file_name)
            extracted_data = extract_payroll_data(file_path)
            payroll_list.append(extracted_data)
            
    df = pd.DataFrame(payroll_list)
    # df.to_csv("payroll_summary.csv", index=False, sep=';', encoding='utf-8')
    df.to_excel("payroll_summary.xlsx")
    return df

# Usage example
df_results = process_directory('./holerites')