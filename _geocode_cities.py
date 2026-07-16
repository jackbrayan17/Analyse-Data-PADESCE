import sqlite3, json, time, os, re, unicodedata
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

DB = 'backup_20260713_092630.sqlite3'
CACHE_FILE = 'city_coords_cache.json'

def normalize(s):
    s = s.strip().upper()
    s = unicodedata.normalize('NFKD', s).encode('ASCII', 'ignore').decode('ASCII')
    s = re.sub(r'\s*/\s*.*', '', s)  # keep first part of "Away / Yaounde"
    return s.strip()

conn = sqlite3.connect(DB)
vr = [r[0] for r in conn.execute("SELECT DISTINCT ville_residence FROM apprenants_apprenant WHERE ville_residence IS NOT NULL AND TRIM(ville_residence) != ''").fetchall()]
vf = [r[0] for r in conn.execute("SELECT DISTINCT ville_formation FROM apprenants_apprenant WHERE ville_formation IS NOT NULL AND TRIM(ville_formation) != ''").fetchall()]
fl = [r[0] for r in conn.execute("SELECT DISTINCT ville FROM formations_lieu WHERE ville IS NOT NULL AND TRIM(ville) != ''").fetchall()]
conn.close()

all_cities_raw = sorted(set(vr + vf + fl))

# Build clean mapping
city_map = {}
for c in all_cities_raw:
    c_clean = normalize(c)
    if c_clean and c_clean not in ('X', 'ZAP', 'SUD-OUEST', 'CODEA-IAO'):
        city_map[c_clean] = c

# Load cache
cache = {}
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, 'r', encoding='utf-8') as f:
        cache = json.load(f)
    print(f'Loaded {len(cache)} cached cities')

# Geocode missing ones
to_geocode = [c for c in city_map if c not in cache]
print(f'Total clean cities: {len(city_map)}, to geocode: {len(to_geocode)}')

if to_geocode:
    geolocator = Nominatim(user_agent='pad-esce-geo/1.0')
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.2)
    for i, c in enumerate(to_geocode):
        try:
            location = geocode(f'{city_map[c]}, Cameroun')
            if location:
                cache[c] = {'lat': location.latitude, 'lng': location.longitude}
                print(f'  [{i+1}/{len(to_geocode)}] {city_map[c]} -> ({location.latitude:.4f}, {location.longitude:.4f})')
            else:
                cache[c] = None
                print(f'  [{i+1}/{len(to_geocode)}] {city_map[c]} -> NOT FOUND')
        except Exception as e:
            cache[c] = None
            print(f'  [{i+1}/{len(to_geocode)}] {city_map[c]} -> ERROR: {e}')

    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)
    print(f'Saved {len(cache)} cities to cache')

# Report
found = sum(1 for v in cache.values() if v is not None)
not_found = sum(1 for v in cache.values() if v is None)
print(f'\nGeocoded: {found} found, {not_found} not found')

# Show not found
if not_found > 0:
    print('\nNot found:')
    for k, v in cache.items():
        if v is None:
            print(f'  - {city_map.get(k, k)}')
