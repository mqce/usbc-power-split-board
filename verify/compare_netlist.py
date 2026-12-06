"""Pin-for-pin compare: intended_netlist.json vs kicad-cli exported netlist (kicadsexpr)."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
txt = open(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'verify/netlist.net', encoding='utf-8').read()
intended = {k: v for k, v in json.load(open(ROOT / 'intended_netlist.json', encoding='utf-8')).items() if not k.startswith('_')}
def parse(t):
    toks=re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+',t); st=[[]]
    for k in toks:
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k.strip('"'))
    return st[0][0]
def kids(n,tag): return [c for c in n if isinstance(c,list) and c and c[0]==tag]
def val(n,tag):
    k=kids(n,tag); return k[0][1] if k and len(k[0])>1 else None
root=parse(txt)
nets={}; pinname={}
for net in kids(kids(root,'nets')[0],'net'):
    name=val(net,'name').lstrip('/'); s=set()
    for nd in kids(net,'node'):
        r,pn=val(nd,'ref'),val(nd,'pin'); s.add((r,pn)); pinname[(r,pn)]=val(nd,'pinfunction') or ''
    nets[name]=s
# pin names from libparts (pinfunction is not always emitted)
lp={}
for part in kids(kids(root,'libparts')[0],'libpart'):
    key=(val(part,'lib'),val(part,'part')); pins={}
    for pk in kids(part,'pins'):
        for pin in kids(pk,'pin'): pins[val(pin,'num')]=val(pin,'name')
    lp[key]=pins
for c in kids(kids(root,'components')[0],'comp'):
    ref=val(c,'ref'); ls=kids(c,'libsource')[0]; pins=lp.get((val(ls,'lib'),val(ls,'part')),{})
    for (r,pn) in list(pinname):
        if r==ref and pn in pins: pinname[(r,pn)]=pins[pn]
allpins=defaultdict(list)
for (r,p),nm in pinname.items(): allpins[r].append((p,nm))
def expand(spec):
    r,p=spec.split('.',1)
    hit=[(r,pp) for pp,nm in allpins.get(r,[]) if pp==p]
    if not hit: hit=[(r,pp) for pp,nm in allpins.get(r,[]) if nm.replace('/','')==p.replace('/','')]
    return hit
ok=True; report=[]
for net,pins in intended.items():
    exp=set()
    for sp in pins:
        h=expand(sp)
        if not h: report.append(f'MISSING-PIN {net}: {sp} not found in netlist'); ok=False
        exp|=set(h)
    got=nets.get(net)
    if got is None: report.append(f'MISSING-NET {net}'); ok=False; continue
    if exp!=got:
        ok=False; report.append(f'DIFF {net}: missing={sorted(exp-got)} extra={sorted(got-exp)}')
    else: report.append(f'OK   {net}: {len(got)} pins')
extra=[n for n in nets if n not in intended and not n.startswith('unconnected-') and not n.startswith('Net-(')]
unc=[n for n in nets if n.startswith('unconnected-')]
other=[(n,sorted(nets[n])) for n in nets if n.startswith('Net-(')]
report.append(f'nets in board not in intent: {extra}; unnamed nets: {other}; unconnected (NC) nets: {len(unc)}')
print('\n'.join(report)); print('RESULT', 'PASS' if ok and not extra and not other else 'FAIL')
