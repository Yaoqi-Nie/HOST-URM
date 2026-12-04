from pathlib import Path
import datetime as dt
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ('official_population_1970_2010.csv', 'https://data.cityofnewyork.us/api/v3/views/xi7c-iiu2/export.csv?accessType=DOWNLOAD', 'https://data.cityofnewyork.us/d/xi7c-iiu2'),
    ('official_hvi_nta_2020.csv', 'https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/hvi-nta-2020.csv', 'https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/'),
    ('official_community_health_profiles_2026.xlsx', 'https://home4.nyc.gov/assets/doh/downloads/excel/episrv/2026-chp-pud.xlsx', 'https://home4.nyc.gov/site/doh/data/data-publications/profiles.page'),
    ('official_acs_profile_metadata.json', 'https://data.cityofnewyork.us/api/views/kvuc-fg9b.json', 'https://data.cityofnewyork.us/d/kvuc-fg9b'),
]

records = []
for name, url, landing in SOURCES:
    record = {'local_file': name, 'download_url': url, 'landing_page': landing, 'accessed_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'usage': 'Reference source only; no original model values replaced or claimed verified.'}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (public academic provenance audit)'})
        with urllib.request.urlopen(req, timeout=45) as response:
            blob = response.read()
            record.update(resolved_url=response.geturl(), content_type=response.headers.get('Content-Type'), last_modified=response.headers.get('Last-Modified'))
        (ROOT / name).write_bytes(blob)
        record.update(status='downloaded', bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest())
    except Exception as exc:
        record.update(status='unavailable', error=str(exc))
    records.append(record)
    print(name, record['status'], record.get('bytes', record.get('error')))
(ROOT / 'official_input_reference_downloads.json').write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
