from pathlib import Path
import shutil,json
R=Path(__file__).resolve().parents[1]
output=R/'_site'
assert not output.exists(),'Use a fresh build destination'
output.mkdir()
for name in json.loads((R/'PUBLICATION_MANIFEST.json').read_text())['files']:
 shutil.copy2(R/'site'/name,output/name)
