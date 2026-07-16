import os
import sys
import sqlite3

try:
    import openpyxl
except Exception:
    openpyxl = None

def inspect_sqlite(db_path: str):
    print(f"\n=== SQLITE: {db_path} ===")
    if not os.path.exists(db_path):
        print("File not found")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [r[0] for r in cur.fetchall()]
    print("tables_count:", len(tables))
    print("tables:", tables)

    for t in tables[:10]:
        print(f"\n--- Table: {t} ---")
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = cur.fetchall()  # cid, name, type, notnull, dflt_value, pk
        col_names = [c[1] for c in cols]
        col_types = [c[2] for c in cols]
        print("columns_count:", len(col_names))
        print("columns:", list(zip(col_names, col_types)))

        # Fetch a small sample
        try:
            cur.execute(f"SELECT * FROM '{t}' LIMIT 5")
            rows = cur.fetchall()
            print("sample_rows:")
            for r in rows:
                print(r)
        except Exception as e:
            print("sample_fetch_error:", repr(e))

    conn.close()


def inspect_excel(xlsx_path: str):
    print(f"\n=== EXCEL: {xlsx_path} ===")
    if not os.path.exists(xlsx_path):
        print("File not found")
        return
    if openpyxl is None:
        print("openpyxl not available")
        return

    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    print("sheets:", wb.sheetnames)

    for name in wb.sheetnames[:10]:
        ws = wb[name]
        print(f"\n--- Sheet: {name} ---")
        # Get first 5 rows
        rows = []
        for i, row in enumerate(ws.iter_rows(min_row=1, max_row=6, values_only=True), start=1):
            rows.append(list(row))
        for r in rows:
            print(r)


def main():
    base = r"c:/Users/Ultra Tech/Desktop/NAUMUR/EYOUM"
    db_path = os.path.join(base, 'backup_20260713_092630.sqlite3')
    xlsx_path = os.path.join(base, 'Classeur1.xlsx')

    inspect_sqlite(db_path)
    inspect_excel(xlsx_path)

if __name__ == '__main__':
    main()

