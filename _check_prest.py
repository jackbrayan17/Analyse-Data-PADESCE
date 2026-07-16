import sqlite3, pandas as pd
from pathlib import Path

conn = sqlite3.connect(str(Path('backup_20260713_092630.sqlite3')))
p = pd.read_sql('SELECT id, prestataire_id FROM formations_prestation', conn)
c = pd.read_sql('SELECT id, prestation_id FROM formations_classe', conn)
a = pd.read_sql('SELECT id, classe_id FROM apprenants_apprenant', conn)
conn.close()

m1 = a.merge(c, left_on='classe_id', right_on='id', how='left', suffixes=('', '_c'))
m2 = m1.merge(p, left_on='prestation_id', right_on='id', how='left', suffixes=('', '_p'))

col = 'prestataire_id'
print(f"Apprenants avec {col}: {m2[col].notna().sum()}/{len(m2)}")
print(f"Prestataires distincts: {m2[col].nunique()}")
print()
print('Distribution par prestataire (top 15):')
vc = m2[col].value_counts()
print(vc.head(15).to_string())
print(f'\nMin: {vc.min()}, Max: {vc.max()}, Mean: {vc.mean():.0f}')
print(f'Prestataires avec < 10 apprenants: {(vc<10).sum()}')
