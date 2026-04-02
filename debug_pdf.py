import pdfplumber
import os

file_path = 'holerites/19854_10_2020.pdf'
with pdfplumber.open(file_path) as pdf:
    first_page = pdf.pages[0]
    text = first_page.extract_text()
    print("--- TEXT CONTENT ---")
    print(text)
    
    print("\n--- TABLE CONTENT ---")
    tables = first_page.extract_tables()
    for i, table in enumerate(tables):
        print(f"Table {i}:")
        for row in table:
            print(row)
