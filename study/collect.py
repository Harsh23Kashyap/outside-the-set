"""Execute the prospective finite-universe study once, retaining raw decisions."""
from pathlib import Path
from collections import OrderedDict
import hashlib,json,random,shutil,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
N=1048576
RATIOS=[2,4,8,16]
SEEDS=[3,13,53]
LENGTH=20000

def key(index,configuration):
    return (index*1103515245+12345+104729*configuration)&0x7fffffff

def generate(configuration,ratio,stream_index,unseen,hot):
    rng=random.Random(2026121600+100*configuration+stream_index)
    rows=[]
    for _ in range(LENGTH):
        if rng.random()<.1:
            category='positive';start=0;count=N
        elif rng.random()<unseen:
            category='unseen';start=N+ratio*N;count=65536
        else:
            category='known';start=N;count=ratio*N
        index=start+rng.randrange(1024 if rng.random()<hot else count)
        rows.append([index,key(index,configuration),category])
    return rows

def replay(rows,decisions,positive,arm):
    cache=OrderedDict()
    metrics=dict(errors=0,probes=0,filter_evaluations=0,hits=0,admissions=0,evictions=0)
    trace=[]
    for step,((index,k,category),decision) in enumerate(zip(rows,decisions)):
        truth=k in positive
        cached=arm in ['all_negative','candidate_negative'] and k in cache
        probe=False
        if cached:
            metrics['hits']+=1;cache.move_to_end(k);answer=False
        else:
            metrics['filter_evaluations']+=1
            if arm=='unsafe': answer=bool(decision)
            else:
                probe=bool(decision)
                metrics['probes']+=int(probe)
                answer=truth if probe else False
                if not answer and (arm=='all_negative' or (arm=='candidate_negative' and probe)):
                    cache[k]=None;metrics['admissions']+=1
                    if len(cache)>256:
                        cache.popitem(last=False);metrics['evictions']+=1
        metrics['errors']+=int(answer!=truth)
        if step<160:
            trace.append({'step':step+1,'key':k,'category':category,'filter':decision,'truth':truth,'answer':answer,'cached':cached,'probe':probe,'cache_size':len(cache),'cumulative_probes':metrics['probes']})
    return {'metrics':metrics,'trace':trace}

def main():
    freeze=json.loads((ROOT/'STUDY_FREEZE.json').read_text())
    for name,digest in freeze['files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert shutil.disk_usage(ROOT).free>=4*1024**3,'Disk headroom below registered gate'
    out=ROOT/'first-results';out.mkdir(exist_ok=False)
    started=time.time();status={'state':'running','started':started,'configurations':[]}
    (out/'execution.json').write_text(json.dumps(status,indent=2)+'\n')
    records=[]
    for c,(ratio,seed) in enumerate((r,s) for r in RATIOS for s in SEEDS):
        folder=out/f'config-{c:02}';folder.mkdir()
        streams=[]
        for si,(unseen,hot) in enumerate((u,h) for u in [.25,.75] for h in [0,.9]):
            streams.append({'id':si,'unseen':unseen,'hot':hot,'queries':generate(c,ratio,si,unseen,hot)})
        (folder/'queries.json').write_text(json.dumps(streams,separators=(',',':'))+'\n')
        flat=[row for stream in streams for row in stream['queries']]
        payload=f'{seed} {N} {ratio*N} {len(flat)} {c}\n'+'\n'.join(str(row[1]) for row in flat)+'\n'
        (folder/'input.txt').write_text(payload)
        begin=time.time();entry={'configuration':c,'ratio':ratio,'seed':seed,'state':'running'}
        status['configurations'].append(entry)
        (out/'execution.json').write_text(json.dumps(status,indent=2)+'\n')
        try:
            result=subprocess.run([str(ROOT/'build/filter')],input=payload,text=True,capture_output=True,timeout=300)
            (folder/'stdout.txt').write_text(result.stdout);(folder/'stderr.txt').write_text(result.stderr)
            entry['returncode']=result.returncode
            tokens=[int(x) for x in result.stdout.split()]
            assert result.returncode==0,'child process failure'
            assert tokens,'empty output'
            entry['logical_bits']=tokens[0]
            if tokens[0]<0:
                entry['state']='construction_failed'
                assert len(tokens)==1,'unexpected decisions after build failure'
            else:
                assert len(tokens)==len(flat)+1,'wrong decision count'
                assert set(tokens[1:])<={0,1},'nonboolean decisions'
                entry['state']='complete'
                positive={key(i,c) for i in range(N)}
                for stream in streams:
                    si=stream['id'];rows=stream['queries'];ds=tokens[1+si*LENGTH:1+(si+1)*LENGTH]
                    arms={a:replay(rows,ds,positive,a) for a in ['unsafe','verify_all','all_negative','candidate_negative']}
                    errors={cat:sum(bool(d)!=(k in positive) for (_,k,label),d in zip(rows,ds) if label==cat) for cat in ['positive','known','unseen']}
                    records.append({'configuration':c,'ratio':ratio,'seed':seed,'stream':si,'unseen':stream['unseen'],'hot':stream['hot'],'queries':LENGTH,'logical_bits':tokens[0],'static_errors_by_category':errors,'arms':arms})
                del positive
        except subprocess.TimeoutExpired as error:
            entry['state']='timeout'
            (folder/'stdout.txt').write_text(str(error.stdout or ''))
            (folder/'stderr.txt').write_text(str(error.stderr or ''))
        except Exception as error:
            entry['state']='failed';entry['error']=repr(error)
        entry['seconds']=time.time()-begin
        (out/'execution.json').write_text(json.dumps(status,indent=2)+'\n')
        print(c,entry['state'],entry.get('logical_bits'),flush=True)
    status.update(state='complete',ended=time.time(),seconds=time.time()-started)
    (out/'execution.json').write_text(json.dumps(status,indent=2)+'\n')
    (out/'records.json').write_text(json.dumps(records,separators=(',',':'))+'\n')
    primary=[r for r in records if r['unseen']==.75 and r['hot']==.9]
    differences=[r['arms']['all_negative']['metrics']['probes']-r['arms']['candidate_negative']['metrics']['probes'] for r in primary]
    summary={'planned_filters':12,'successful_filters':sum(e['state']=='complete' for e in status['configurations']),'retained_streams':len(records),'primary_filters':len(primary),'primary_saved_probes':differences,'primary_mean_saved_probe_fraction':sum(differences)/(LENGTH*len(differences)) if differences else None,'primary_fixes':sum(x>0 for x in differences),'primary_regressions':sum(x<0 for x in differences),'primary_ties':sum(x==0 for x in differences),'unsafe_errors':sum(r['arms']['unsafe']['metrics']['errors'] for r in records),'safe_arm_errors':{a:sum(r['arms'][a]['metrics']['errors'] for r in records) for a in ['verify_all','all_negative','candidate_negative']},'generalization':'Fixed authored immutable-positive-set query streams only; ordinary negative-cache admission, no novel filter or speedup claim.'}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
