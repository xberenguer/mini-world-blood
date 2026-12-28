"""Offline shared VRD1/VST1 and traffic centreline geometry.

Input is ONE ordered way in global strip_xy samples, not display pixels, lon/lat
or raw integers scaled by 64. Preserve breaks between ways and invalid runs.
Protected indices are zero-based and keep both incident chords unchanged.
Supply contacts from the complete network before clipping or subdivision.
"""
from math import atan2, ceil, degrees, isfinite, sqrt

A, B, C, D = .277079, -.267761, -.186376, -.195327
DET = A*D - B*C


def ground(q):
    """Inverse strip_xy in the project's nominal east/north metres."""
    x, y = q
    return complex(D*x - B*y, A*y - C*x) / DET


def project(p):
    return (A*p.real+B*p.imag, C*p.real+D*p.imag)


def _turn(a,b,c):
    return (b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])


def _curve(a,b,c,cap,tol,grid,angle,radius,min_chords):
    u,v = b-a,c-b
    left,right = abs(u),abs(v)
    if min(left,right)<6.4:
        return []
    u,v = u/left,v/right
    z = v/u
    if not .2 <= abs(degrees(atan2(z.imag,z.real))) <= angle:
        return []
    axis = (u+v)/abs(u+v)
    s = abs((u/axis).imag)
    m = (u/axis).imag/(u/axis).real
    # Reserve worst-case half-grid error in both coordinates. Limit *both*
    # sides of a shared edge to 47%, leaving a nonoverlapping straight.
    # max norm of inverse projected (+/-0.5, +/-0.5) is 2.268139 m.
    # The apex misses the pivot by (7/18)*h*sin(half turn).
    available = cap - 1e-8 - (2.27/grid if grid else 0.)
    h = min(.47*min(left,right), available*18/(7*s))
    if h<3 or h*s*7/18 < .06:
        return []
    length = h*abs(u+v)
    if 3*length/(8*abs(m)) < radius:
        return []
    # C2 graph. Slope changes monotonically. Its second derivative rises,
    # plateaus and falls, with max absolute value 8*abs(m)/(3*length).
    # Piecewise-linear chord error before snapping <= L*abs(m)/(3*n*n).
    n = 2*max(min_chords//2, ceil(.5*sqrt(length*abs(m)/(3*tol))))
    if n>32:
        return []
    pts=[]
    for j in range(n+1):
        f=j/n
        t=min(j,n-j)/n
        y=t-(16/9)*(t**3-max(0.,t-.25)**3)
        x,y=project(b-h*u+axis*length*complex(f,m*y))
        pts.append((round(x*grid)/grid,round(y*grid)/grid) if grid else (x,y))
    return pts


def _prune(pins,groups,sign):
    # The two ends of a shallow snapped arc can turn against the bend.
    # Trim generated samples only, with the actual neighbouring arcs in place.
    # Keep the midpoint to maintain a matched station at every source pin.
    mids=[g[len(g)//2] if g else None for g in groups]
    active={i for i,g in enumerate(groups) if g}
    def same(i,j):
        return j in active and sign[i]*sign[j]>0
    while active:
        rejected={i for i in active if not (same(i,i-1) or same(i,i+1))}
        changed=False
        for i in sorted(active-rejected):
            left=groups[i-1][-1] if groups[i-1] else pins[i-1]
            right=groups[i+1][0] if groups[i+1] else pins[i+1]
            stack=[left]
            for p in (*groups[i],right):
                while len(stack)>1 and sign[i]*_turn(stack[-2],stack[-1],p)<=0:
                    stack.pop()
                stack.append(p)
            kept=stack[1:-1]
            if len(kept)<3 or mids[i] not in kept:
                rejected.add(i)
            elif len(kept)<len(groups[i]):
                groups[i]=kept
                changed=True
        for i in rejected:
            groups[i]=[]
        active-=rejected
        if not changed and not rejected:
            break
    line,anchors=[],[]
    for i,g in enumerate(groups):
        anchors.append(len(line)+(g.index(mids[i]) if g else 0))
        line.extend(g or [pins[i]])
    return line,anchors


def fit_way(points, protected=(), *, max_deviation_m=1.5, tolerance_m=.06,
            grid=64, max_angle_deg=32., min_radius_m=12., min_chords=4):
    """Return (path, anchors). anchors[i] locates the original or rounded pin.

    Set grid=0 for unsnapped generated points. grid=64 matches the road packs.
    min_chords=2 reduces records at the expense of shallow bend coverage.
    tolerance_m controls analytic arc tessellation, before snapping and pruning.
    max_deviation_m bounds the final sampled line on either side of the input.
    Endpoints are always fixed. Explicit locks also preserve incident edges.
    """
    if not (0<max_deviation_m<=1.5 and .001<=tolerance_m<=1 and
            .2<=max_angle_deg<=45 and 1<=min_radius_m<=10000 and
            type(min_chords) is int and min_chords in (2,4,6,8) and
            type(grid) is int and (grid==0 or 64<=grid<=65536)):
        raise ValueError("invalid rounding limits")
    pts=[(x,y) for x,y in points]
    n=len(pts)
    if any(not isfinite(v) for p in pts for v in p):
        raise ValueError("split at missing coordinates")
    locks=set(protected)
    if any(type(i) is not int or not 0<=i<n for i in locks):
        raise ValueError("invalid protected index")
    if n<4 or pts[0]==pts[-1]:
        return pts,list(range(n))
    # Same evaluation order in both directions, including grid ties.
    reverse=pts[-1]<pts[0]
    if reverse:
        pts.reverse()
        locks={n-1-i for i in locks}
    seen={}
    for i,p in enumerate(pts):
        if p in seen:
            locks.update((i,seen[p]))
        seen[p]=i
    metres=list(map(ground,pts))
    for i in range(1,n-1):
        a,b,c=metres[i-1:i+2]
        if ((b-a).conjugate()*(c-b)).real<=.707107*abs(b-a)*abs(c-b):
            locks.add(i)  # right angles, sharp corners, reversals, duplicate legs
    blocked={i+d for i in locks for d in (-1,0,1)}
    groups=[[] for _ in pts]
    sign=[0]*n
    for i in range(1,n-1):
        if i not in blocked:
            sign[i]=_turn(*pts[i-1:i+2])
    for i in range(1,n-1):
        if sign[i]*sign[i-1]>0 or sign[i]*sign[i+1]>0:
            groups[i]=_curve(*metres[i-1:i+2],max_deviation_m,tolerance_m,
                             grid,max_angle_deg,min_radius_m,min_chords)
    line,anchors=_prune(pts,groups,sign)
    if reverse:
        line.reverse()
        anchors=[len(line)-1-j for j in reversed(anchors)]
    return line,anchors


def round_way(points, protected=(), **options):
    """Drop-in projected floating point API. Use fit_way for a traffic pin map."""
    return fit_way(points,protected,**options)[0]


def round_q64(points, protected=(), **options):
    """Adapter for valley_roads.xy, before append. Preserve breaks verbatim."""
    points=list(points)
    if None in points:
        return list(points)
    line=round_way([(x/64,y/64) for x,y in points],protected,grid=64,**options)
    return [(round(x*64),round(y*64)) for x,y in line]
