"""Create a disclosed local integration copy; preserve the pinned checkout."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]

def prepare():
    target=ROOT/'build/include'
    target.mkdir(parents=True,exist_ok=True)
    changes=[]
    for name in ['MurmurHash.h','Bloomier.h','Algorithm1.h']:
        source=(ROOT/'upstream/src'/name).read_text()
        edited=source
        if name=='Bloomier.h':
            needle='        hashseed=_hashseed;\n    }'
            assert source.count(needle)==2
            # Only the constructor has fingerprintlen and d assignments before this line.
            constructor='        d=_d;\n        hashseed=_hashseed;\n'
            assert source.count(constructor)==1
            edited=source.replace(constructor,constructor+'        this->FingerSeed=FingerSeed;\n',1)
        (target/name).write_text(edited)
        changes.append({'file':name,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'local_sha256':hashlib.sha256(edited.encode()).hexdigest(),'changed':source!=edited})
    return changes

if __name__=='__main__':
    print(json.dumps(prepare(),indent=2))
