from pathlib import Path
import csv
import datetime
import hashlib
import json
import urllib.request

OUT = Path(__file__).resolve().parent
URL = 'https://data.cityofnewyork.us/api/v3/views/5crt-au7u/query.geojson?accessType=DOWNLOAD'
META_URL = 'https://data.cityofnewyork.us/api/views/5crt-au7u.json'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent':'Scientific-figure-source-audit/1.0'})
    with urllib.request.urlopen(req, timeout=40) as response:
        return response.read(), dict(response.headers), response.geturl()

raw, headers, final_url = get(URL)
raw_file = OUT/'nyc_community_districts_official_raw.geojson'
raw_file.write_bytes(raw)
source = json.loads(raw)
assert source['type'] == 'FeatureCollection'
print('Downloaded', len(raw), 'bytes;',len(source['features']),'features',flush=True)
features = []
excluded = []
prefixes = {1:'MN',2:'BX',3:'BK',4:'QN',5:'SI'}
max_cd = {1:12,2:12,3:18,4:14,5:3}
for feature in source['features']:
    p = feature['properties']
    normalized = {k.lower().replace('_',''):v for k,v in p.items()}
    code = int(normalized['borocd'])
    borough, district = divmod(code,100)
    if borough in max_cd and 1<=district<=max_cd[borough]:
        feature['properties']['cd_code'] = prefixes[borough]+f'{district:02d}'
        features.append(feature)
    else:
        excluded.append(code)
assert len(features)==59, f'Expected 59 districts, found {len(features)}'
codes = {f['properties']['cd_code'] for f in features}
assert len(codes)==59
data = OUT.parent/'source_model/data/nyc_59cd_spatiotemporal.csv'
with data.open(encoding='utf-8',newline='') as stream:
    model_codes = {row['cd_code'] for row in csv.DictReader(stream)}
assert codes==model_codes, f'District-code mismatch: {codes ^ model_codes}'
geometry_types = sorted({f['geometry']['type'] for f in features})
assert set(geometry_types)<= {'Polygon','MultiPolygon'}
result = {'type':'FeatureCollection','features':features}
filtered = json.dumps(result,separators=(',',':')).encode('utf-8')
(OUT/'nyc_community_districts.geojson').write_bytes(filtered)
metadata = None
try:
    meta_raw, _, _ = get(META_URL)
    (OUT/'nyc_community_districts_metadata.json').write_bytes(meta_raw)
    metadata = json.loads(meta_raw)
except Exception as exc:
    print('Metadata download failed:',type(exc).__name__,str(exc),flush=True)
utc = datetime.datetime.now(datetime.timezone.utc)
provenance = {
    'publisher':'New York City Department of City Planning (DCP), via NYC Open Data',
    'dataset_page':'https://data.cityofnewyork.us/City-Government/Community-Districts/5crt-au7u',
    'download_url':URL,'resolved_url':final_url,'metadata_url':META_URL,
    'accessed_utc':utc.isoformat(),
    'accessed_Asia_Shanghai':utc.astimezone(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    'raw_file':raw_file.name,'raw_sha256':hashlib.sha256(raw).hexdigest(),
    'filtered_file':'nyc_community_districts.geojson',
    'filtered_sha256':hashlib.sha256(filtered).hexdigest(),
    'raw_feature_count':len(source['features']),'community_district_count':len(features),
    'excluded_joint_interest_area_codes':sorted(excluded),
    'geometry_types':geometry_types,
    'transformation':'Only filter 59 community districts by BoroCD ranges and add cd_code; no geometry simplification or coordinate changes.',
    'code_mapping':{'101':'MN01','201':'BX01','301':'BK01','401':'QN01','501':'SI01'},
    'matched_archived_model_codes':sorted(codes),
    'scientific_limit':'Official geography validates the boundary layer only. Colours must be described as simulated functionality. This does not verify demographic, hazard, model-parameter, or recovery values.',
    'http_last_modified':headers.get('Last-Modified'),
    'dataset_description':metadata.get('description') if metadata else None,
    'rowsUpdatedAt':metadata.get('rowsUpdatedAt') if metadata else None,
}
(OUT/'nyc_community_districts_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
print(json.dumps({'validated_count':59,'excluded_count':len(excluded),'geometry_types':geometry_types,'codes_match':True}),flush=True)
