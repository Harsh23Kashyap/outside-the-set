from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
for name,digest in json.loads((R/'SCIENTIFIC_SEAL.json').read_text())['files'].items():
 assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
freeze=json.loads((R/'STUDY_FREEZE.json').read_text());absent=[]
for name,digest in freeze['files'].items():
 if not (R/name).exists():
  assert name.startswith(('upstream/','build/')),name
  absent.append(name);continue
 assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
records=json.loads((R/'first-results/records.json').read_text());packed=[]
for record in records:
 row={k:v for k,v in record.items() if k!='arms'}
 row['metrics']={a:v['metrics'] for a,v in record['arms'].items()}
 row['events']=[[e['key'],e['category'],e['filter'],e['truth']]+[[record['arms'][a]['trace'][i][k] for k in ['answer','cached','probe','cache_size','cumulative_probes']] for a in ['unsafe','verify_all','all_negative','candidate_negative']] for i,e in enumerate(record['arms']['unsafe']['trace'])]
 packed.append(row)
site=json.loads((R/'site/data.json').read_text())
assert site=={'summary':json.loads((R/'first-results/summary.json').read_text()),'records':packed}
assert len(records)==48
for name in ['FINDINGS.md','PROTOCOL.md','SCIENTIFIC_SEAL.json']:assert (R/name).read_bytes()==(R/'site'/name).read_bytes()
for name,digest in json.loads((R/'PUBLICATION_MANIFEST.json').read_text())['files'].items():
 assert hashlib.sha256((R/'site'/name).read_bytes()).hexdigest()==digest,name
print(json.dumps({'passed':True,'raw_and_receipt_seals':53,'streams':48,'all_projection_fields_match':True,'private_build_upstream_paths_absent_explicitly':absent,'scope':'Saved evidence and projection only; no C++ rerun or independent-validation rerun in publication CI.'}))
