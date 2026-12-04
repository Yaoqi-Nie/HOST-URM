from pathlib import Path
import ast
import csv
import datetime as dt
import json

ROOT=Path(__file__).resolve().parent
MODEL=ROOT.parent/'source_model'/'empirical_urban_data.py'
tree=ast.parse(MODEL.read_text(encoding='utf-8-sig'))
rows=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id=='NYC_59_CDS')
assert len(rows)==59
with (ROOT/'official_hvi_nta_2020.csv').open(encoding='utf-8-sig',newline='') as f:
    hvi=list(csv.DictReader(f))
groups={}
for r in hvi:
    groups.setdefault(r['CDTACode'],set()).add(r['HVI_RANK'])
multi={k:sorted(v) for k,v in groups.items() if k in {r[0] for r in rows} and len(v)>1}
with (ROOT/'official_population_1970_2010.csv').open(encoding='utf-8-sig',newline='') as f:
    pop=list(csv.DictReader(f))
prefix={'Manhattan':'MN','Bronx':'BX','Brooklyn':'BK','Queens':'QN','Staten Island':'SI'}
popmap={prefix[r['Borough']]+f"{int(r['CD Number']):02d}":int(r['2010 Population'].replace(',','')) for r in pop}
comparison=[{'cd_code':r[0],'model_population':r[5]*1000,'official_2010_population':popmap[r[0]],'equal':r[5]*1000==popmap[r[0]]} for r in rows]
sources={
 'boundaries':'https://data.cityofnewyork.us/City-Government/Community-Districts/5crt-au7u',
 'population':'https://data.cityofnewyork.us/d/xi7c-iiu2',
 'acs_profiles':'https://data.cityofnewyork.us/d/kvuc-fg9b',
 'health_profiles':'https://home4.nyc.gov/site/doh/data/data-publications/profiles.page',
 'hvi':'https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/',
 'hvi_download':'https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/hvi-nta-2020.csv',
 'canopy':'https://www.nyc.gov/assets/climate/downloads/pdfs/NYC-Urban-Forest-Plan-2026.pdf',
 'fema_map':'https://www.nyc.gov/site/floodmaps/about/about-flood-maps.page',
 'stormwater':'https://data.cityofnewyork.us/Environment/NYC-Stormwater-Flood-Maps/9i7c-xyvv/about_data',
}
fields=[
 {'field':'cd_code / boundary geometry','status':'verified geographic correspondence only','evidence':'Official DCP release 26c; 59 unique district codes exactly match model codes. 12 joint-interest areas excluded. Geometry is unchanged.','source_keys':['boundaries']},
 {'field':'lon / lat','status':'not verified as official centroids','evidence':'Model uses hardcoded representative coordinates. Official geometry does not establish how these points were chosen; map now uses official polygons instead.','source_keys':['boundaries']},
 {'field':'population_k','status':'original 59 values not traced','evidence':'No year or Census/ACS table is attached to the original tuples. Official reference file covers 1970–2010, so a different number cannot establish error without matching vintage. Comparison is archived only to prevent conflating the model values with this official table.','source_keys':['population','health_profiles']},
 {'field':'median_income_usd','status':'original 59 values not traced','evidence':'Missing ACS vintage, table/variable, geography crosswalk and inflation basis. The identified official ACS profile metadata describes three-year estimates by community district/PUMA; these cannot be assumed identical to exact administrative CDs. The HVI income field is NTA-level.','source_keys':['acs_profiles','hvi','health_profiles']},
 {'field':'green_canopy_pct','status':'original 59 values not traced','evidence':'The code stores fractions despite the pct name; tree canopy, total green space and park area are not interchangeable. Original tuples lack acquisition year, land denominator, raster version or aggregation recipe. The 2026 official Urban Forest Plan documents canopy vintages 2010, 2017 and 2021, but does not verify this hardcoded vector.','source_keys':['canopy']},
 {'field':'hvi_score_1to5','status':'original 59 district scores not traced','evidence':'Official downloadable HVI data are NTA-level with CDTACode correspondence. Several CDTAs contain multiple NTA HVI ranks; the model does not document any weighting or aggregation from NTA ranks to one CD rank.','source_keys':['hvi','hvi_download']},
 {'field':'flood_ida_fema_norm','status':'original 59 normalized values not traced','evidence':'No input flood polygons, Ida observations, exposure denominator, normalization equation or source vintage is attached. FEMA coastal flood maps and rainfall-driven stormwater scenarios describe distinct hazards. Their existence does not validate a combined normalized scalar.','source_keys':['fema_map','stormwater']},
 {'field':'f_nbs / heat_vuln / flood_vuln / income quintile','status':'documented model transformations, not independently measured inputs','evidence':'The source code ranks supplied incomes into quintiles, computes f_nbs=clip(1.45*canopy,0.12,0.65), infra_factor=1.18-0.06*quintile, heat_vuln=clip((0.32+0.13*hvi+0.15*(1-f_nbs))*infra_factor,0.35,1.12), flood_vuln=clip(flood_input*infra_factor,0.35,1.15). Coefficients have no item-level calibration record in this file.','source_keys':[]},
]
result={'audit_time_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'scope':'Finite source-traceability check of NYC_59_CDS; official reference datasets are separate from simulation inputs.','original_rows':59,'sources':sources,'field_audit':fields,'official_hvi_NTA_rows':len(hvi),'official_hvi_CDTAs_with_multiple_ranks':multi,'population_comparison_2010':comparison,'population_exact_matches_to_2010':sum(x['equal'] for x in comparison),'interpretation':'Boundary provenance is resolved. None of the original 59-entry numerical demographic/hazard/environmental vectors is certified by this audit. Report the network as an illustrative scenario informed by public-source categories, not a calibrated observational reconstruction.','no_model_inputs_changed':True}
(ROOT/'nyc_input_traceability.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['NYC 59-DISTRICT INPUT TRACEABILITY AUDIT',result['audit_time_utc'],'',result['interpretation'],'','FIELD FINDINGS']
for item in fields:
    lines.extend(['',item['field']+': '+item['status'],item['evidence']])
    lines.extend(sources[key] for key in item['source_keys'])
lines.extend(['',f'Official HVI NTA rows: {len(hvi)}; model-matched CDTAs with multiple NTA ranks: {len(multi)}.',f'Exact population matches to official 2010 table: {result["population_exact_matches_to_2010"]}/59. Model population vintage is unspecified; this is not a same-year validation.','', 'Official reference downloads, original metadata, resolved URLs, access timestamps and SHA-256 hashes are in official_input_reference_downloads.json. The Community Health Profiles workbook is archived as a candidate source, not used to certify model values.','No model data changed.'])
(ROOT/'nyc_input_traceability.txt').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote traceability audit;',len(multi),'CDTAs have multiple HVI ranks;',result['population_exact_matches_to_2010'],'exact population matches to 2010.')

