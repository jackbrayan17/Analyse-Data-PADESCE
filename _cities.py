import sqlite3, json

conn = sqlite3.connect('backup_20260713_092630.sqlite3')
vr = [r[0] for r in conn.execute("SELECT DISTINCT ville_residence FROM apprenants_apprenant WHERE ville_residence IS NOT NULL AND TRIM(ville_residence) != '' ORDER BY ville_residence").fetchall()]
vf = [r[0] for r in conn.execute("SELECT DISTINCT ville_formation FROM apprenants_apprenant WHERE ville_formation IS NOT NULL AND TRIM(ville_formation) != '' ORDER BY ville_formation").fetchall()]
fl = [r[0] for r in conn.execute("SELECT DISTINCT ville FROM formations_lieu WHERE ville IS NOT NULL AND TRIM(ville) != '' ORDER BY ville").fetchall()]
all_cities = sorted(set(vr + vf + fl))
print(f'Villes residence: {len(vr)}')
print(f'Villes formation: {len(vf)}')
print(f'Villes lieu: {len(fl)}')
print(f'Total uniques: {len(all_cities)}')
print(json.dumps(all_cities, ensure_ascii=False, indent=2))
conn.close()
