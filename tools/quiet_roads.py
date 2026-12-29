"""Bind the audited percentage table to the registered Dec 26 VFO1 only."""
from hashlib import sha256
from pathlib import Path
import sys

PACK = 'bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004'
PCTS = '28ae407364e96246f764c47d83e9e6bd67365aea2c7fae0500f246167d35c56c'

def source(raw, rates):
    if sha256(raw).hexdigest() != PACK or sha256(rates).hexdigest() != PCTS:
        raise ValueError('unregistered inventory or catchment review')
    items=[]
    for k,r in enumerate(rates):
        if not r:
            continue
        p=978556+32*k
        if not (1<=r<100 and raw[p+27]==1 and raw[p+28]==8):
            raise ValueError(f'protected route {k}')
        items.append(f'{k}=>{r},')
    if len(items)!=124:
        raise ValueError('expected 62 directional pairs')
    return """namespace projector

// From tools/quiet_roads.py, for the checked VFO1 only. The keys are
// direction IDs. Percentages scale the unmetered local model, never
// a count station or a through road. See docs/REGIONALTRAFFIC.md.
fn rim_percent(id:u64)->i64 {
    match id {
""" + ''.join('        '+''.join(items[i:i+6])+'\n' for i in range(0,len(items),6))+"""        _=>100
    }
}
"""

if __name__=='__main__':
    print(source(*(Path(p).read_bytes() for p in sys.argv[1:])),end='')
