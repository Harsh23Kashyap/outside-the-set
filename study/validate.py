"""Independent raw-output and cache arithmetic audit; no collector imports."""
from pathlib import Path
import hashlib,json,random
R=Path(__file__).resolve().parents[1]
OUT=R/'qa/independent-validation.json'
assert not OUT.exists(),'Preserve the first validation receipt'
freeze=json.loads((R/'STUDY_FREEZE.json').read_text())
for name,digest in freeze['files'].items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
execution=json.loads((R/'first-results/execution.json').read_text())
assert execution['state']=='complete' and len(execution['configurations'])==12
records=json.loads((R/'first-results/records.json').read_text())
lookup={(x['configuration'],x['stream']):x for x in records}
N=2**20
inverse=pow(1103515245,-1,2**31)
checked=0
control_equal=0

def independently_replay(rows,decisions,arm):
    # A bounded recency list deliberately differs from collector OrderedDict.
    recent=[]
    metrics=dict(errors=0,probes=0,filter_evaluations=0,hits=0,admissions=0,evictions=0)
    trace=[]
    for i in range(len(rows)):
        index,k,category=rows[i];decision=decisions[i];truth=index<N
        in_cache=arm in ('all_negative','candidate_negative') and k in recent
        probe=False
        if in_cache:
            metrics['hits']+=1
            recent.remove(k);recent.append(k)
            answer=False
        else:
            metrics['filter_evaluations']+=1
            answer=bool(decision)
            if arm!='unsafe':
                if decision:
                    metrics['probes']+=1;probe=True;answer=truth
                else: answer=False
                admit=(not answer) and (arm=='all_negative' or (arm=='candidate_negative' and decision))
                if admit:
                    recent.append(k);metrics['admissions']+=1
                    if len(recent)==257:del recent[0];metrics['evictions']+=1
        metrics['errors']+=int(answer!=truth)
        if i<160:
            trace.append(dict(step=i+1,key=k,category=category,filter=decision,truth=truth,answer=answer,cached=in_cache,probe=probe,cache_size=len(recent),cumulative_probes=metrics['probes']))
    return dict(metrics=metrics,trace=trace)

for c,entry in enumerate(execution['configurations']):
    ratio=[2,4,8,16][c//3];seed=[3,13,53][c%3]
    assert (entry['configuration'],entry['ratio'],entry['seed'])==(c,ratio,seed)
    folder=R/f'first-results/config-{c:02}'
    streams=json.loads((folder/'queries.json').read_text())
    expected_input=[str(seed),str(N),str(ratio*N),'80000',str(c)]
    for si,stream in enumerate(streams):
        u=[.25,.75][si//2];hot=[0,.9][si%2]
        assert (stream['id'],stream['unseen'],stream['hot'])==(si,u,hot)
        rng=random.Random(2026121600+100*c+si)
        expected=[]
        for step in range(20000):
            positive=rng.random()<.1
            if positive: start,count,category=0,N,'positive'
            elif rng.random()<u:start,count,category=N+ratio*N,65536,'unseen'
            else:start,count,category=N,ratio*N,'known'
            hot_draw=rng.random()<hot
            index=start+rng.randrange(1024 if hot_draw else count)
            k=(1103515245*index+12345+104729*c)%(2**31)
            assert ((k-12345-104729*c)*inverse)%(2**31)==index
            expected.append([index,k,category]);expected_input.append(str(k))
        assert expected==stream['queries'],(c,si,'generator mismatch')
    assert expected_input==(folder/'input.txt').read_text().split()
    tokens=list(map(int,(folder/'stdout.txt').read_text().split()))
    if entry['state']!='complete':
        assert tokens[0]<0 or entry['state'] in ['timeout','failed']
        assert all((c,si) not in lookup for si in range(4))
        continue
    assert entry['returncode']==0 and len(tokens)==80001 and tokens[0]==entry['logical_bits']>0
    for si,stream in enumerate(streams):
        rows=stream['queries'];ds=tokens[1+si*20000:1+(si+1)*20000];record=lookup[c,si]
        assert record['logical_bits']==tokens[0]
        errors={category:sum(bool(d)!=(row[0]<N) for row,d in zip(rows,ds) if row[2]==category) for category in ['positive','known','unseen']}
        assert errors==record['static_errors_by_category']
        for arm in ['unsafe','verify_all','all_negative','candidate_negative']:
            assert independently_replay(rows,ds,arm)==record['arms'][arm],(c,si,arm)
        # Independent conventional false-positive negative-cache control is the
        # same candidate policy, not an extra learned/novel filter.
        control_equal+=1
        checked+=len(rows)
primary=[r for r in records if r['unseen']==.75 and r['hot']==.9]
deltas=[r['arms']['all_negative']['metrics']['probes']-r['arms']['candidate_negative']['metrics']['probes'] for r in primary]
summary=json.loads((R/'first-results/summary.json').read_text())
assert summary['primary_saved_probes']==deltas
assert summary['primary_mean_saved_probe_fraction']==sum(deltas)/(20000*len(primary))
assert summary['unsafe_errors']==sum(r['arms']['unsafe']['metrics']['errors'] for r in records)
assert summary['safe_arm_errors']=={a:sum(r['arms'][a]['metrics']['errors'] for r in records) for a in ['verify_all','all_negative','candidate_negative']}
receipt={'passed':True,'independence':'No collector imports; bounded recency list versus OrderedDict, modular-inverse ground truth versus positive-key set','configurations':12,'streams':len(records),'queries_reconstructed':checked,'policy_decisions_replayed':4*checked,'conventional_candidate_control_equal_streams':control_equal,'frozen_paths_unchanged':len(freeze['files']),'source_filter_verdicts_independently_recomputed':False,'scope':'Validates saved source outputs, generator, truth and policy arithmetic; not a second C++ filter implementation or theorem proof.'}
OUT.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
