"""Small synthetic checks. No survey files or non-stdlib dependencies."""
import sys,unittest
from pathlib import Path
from math import atan2,degrees,pi
from cmath import exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from outer_curves import fit_way, round_way, round_q64, ground, project


def chain(angles,length=80):
    p=complex(-720,800)
    path=[project(p)]
    for a in angles:
        p+=length*exp(1j*pi*a/180)
        path.append(project(p))
    return path


def turn(a,b,c):
    v=(c-b)/(b-a)
    return degrees(atan2(v.imag,v.real))


def check(points,locked=(),**options):
    """Piecewise-linear monotone correspondence, stronger than pin-only error."""
    n=len(points)
    path,idx=fit_way(points,locked,**options)
    back,bidx=fit_way(points[::-1],{n-1-i for i in locked},**options)
    assert path==back[::-1] and idx==[len(path)-1-j for j in bidx[::-1]]
    if not n:return path,idx,[],0,0
    assert idx[0]==0 and idx[-1]==len(path)-1
    assert path[0]==points[0] and path[-1]==points[-1]
    for i in locked:
        for j in range(max(0,i-1),min(n-1,i+1)):
            assert path[idx[j]:idx[j+1]+1]==points[j:j+2]
    raw=list(map(ground,points))
    out=list(map(ground,path))
    moved=[i for i,j in enumerate(idx) if points[i]!=path[j]]
    movedset=set(moved)
    offsets=[abs(raw[i]-out[j]) for i,j in enumerate(idx)]
    owner=dict(zip(idx,range(n)))
    for i,(s,t) in enumerate(zip(idx,idx[1:])):
        assert t>s
        delta=raw[i+1]-raw[i]
        if not delta:
            assert t==s+1 and out[t]==out[s]
            continue
        prev=0
        for j in range(s+1,t):
            u=((out[j]-raw[i])/delta).real
            assert prev<u<1, (i,u)
            prev=u
            offsets.append(abs(out[j]-(raw[i]+delta*u)))
            owner[j]=i if u<.5 else i+1
        if t>s+1:
            assert all(((out[j+1]-out[j])/delta).real>0 for j in range(s,t))
    assert max(offsets)<=options.get('max_deviation_m',1.5)+1e-8
    signs={i:turn(*raw[i-1:i+2]) for i in moved}
    for i in moved:
        assert any(signs[i]*signs.get(j,0)>0 for j in (i-1,i+1))
    peaks=dict.fromkeys(moved,0.)
    for j in range(1,len(out)-1):
        i=owner[j]
        if i in movedset:
            a=turn(*out[j-1:j+2])
            assert a*signs[i]>0, (i,a,signs[i])
            peaks[i]=max(peaks[i],abs(a))
    return path,idx,[(i,signs[i],peaks[i]) for i in moved],max(offsets),sum(offsets[i] for i in moved)


class Cases(unittest.TestCase):
    def test_shapes(self):
        for angles in ([0]*6,[0,0,90,90],[0,12,12],[0,8,0,8],[0,180,0,180]):
            p=chain(angles)
            self.assertEqual(check(p)[0],p)
        p=chain([0,10,20,30,120,130,140,150])
        q,index,*_=check(p)
        self.assertEqual(q[index[3]:index[5]+1],p[3:6])
    def test_locks(self):
        p=chain(range(0,80,8))
        q,index,changed,*_=check(p,{5})
        self.assertTrue(changed)
        self.assertEqual(q[index[4]:index[6]+1],p[4:7])
        self.assertEqual(round_way(p,range(len(p))),p)
        with self.assertRaises(ValueError):round_way(p,[-1])
    def test_bends_and_error(self):
        for length in (12,25,80,900):
            for grid in (0,64):
                p=chain([0,10,20,30,40,30,20,10],length)
                q,_,changed,err,_=check(p,grid=grid)
                self.assertGreaterEqual(len(changed),4)
                self.assertLessEqual(err,1.5)
                self.assertTrue(all(peak<abs(orig) for _,orig,peak in changed))
        p=chain(range(0,70,10))
        fine=check(p,tolerance_m=.01,grid=0)[0]
        self.assertGreater(len(fine),len(round_way(p,tolerance_m=.2,grid=0)))
        self.assertLessEqual(check(p,max_deviation_m=.35)[3],.35)
    def test_gaps(self):
        for p in ([],[(2,3)],[(2,3)]*4):
            self.assertEqual(round_way(p),p)
        p=chain([0,5,10,15])
        self.assertEqual(check(p+[p[0]])[0],p+[p[0]])
        dup=p[:2]+p[1:]
        self.assertEqual(check(dup)[0],dup)
        q=[(round(64*x),round(64*y)) for x,y in p]
        self.assertEqual(round_q64(q+[None]),q+[None])
        self.assertEqual(round_q64(q)[0],q[0])
        self.assertEqual(round_q64(q)[-1],q[-1])
        with self.assertRaises(ValueError):round_way([(float("nan"),0)])
        with self.assertRaises(ValueError):round_way(p,tolerance_m=0)
        with self.assertRaises(ValueError):round_way(p,max_deviation_m=1.51)

if __name__=='__main__':
    unittest.main()
