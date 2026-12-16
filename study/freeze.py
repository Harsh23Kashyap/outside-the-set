"""Create a new local reproduction freeze after preserving the published one."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
p=R/'STUDY_FREEZE.json'
assert not p.exists(),'Preserve the reference freeze before making a new local freeze'
paths=['PROTOCOL.md','SOURCE_READING.md','READING_PROGRESS.json','study/collect.py','study/filter.cpp','study/prepare.py','build/filter']
paths += [str(x.relative_to(R)) for x in (R/'upstream/src').glob('*.h')]
paths += [str(x.relative_to(R)) for x in (R/'build/include').glob('*.h')]
assert len(paths)==14
p.write_text(json.dumps({'planned_filters':12,'planned_queries':960000,'scientific_collection_started':False,'scope':'New local reproduction freeze; published reference preserved separately','files':{x:hashlib.sha256((R/x).read_bytes()).hexdigest() for x in paths}},indent=2)+'\n')
