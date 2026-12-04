from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
import json,hashlib,datetime
ROOT=Path(__file__).resolve().parent
base='https://data.ny.gov'
urls={'mta_metadata.json':base+'/api/views/vxuj-8kew.json','mta_daily_20210801_20210915.json':base+'/resource/vxuj-8kew.json?'+urlencode({'$where':"date >= '2021-08-01T00:00:00' AND date < '2021-09-16T00:00:00'",'$order':'date','$limit':'5000'})}
provenance={}
for filename,url in urls.items():
    with urlopen(Request(url,headers={'User-Agent':'Research-data-reproducibility/1.0'}),timeout=30) as r:raw=r.read()
    obj=json.loads(raw);(ROOT/filename).write_bytes(raw)
    provenance[filename]={'url':url,'downloaded_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(raw).hexdigest(),'records':len(obj) if isinstance(obj,list) else None}
    print(filename,len(raw),len(obj) if isinstance(obj,list) else obj.get('name'),flush=True)
(ROOT/'mta_download_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf8')
