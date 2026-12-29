"""Build the private LAD1 table. The Blood renderer needs no GIS or Python.

Inputs are the LST1 handoff and the LA-AADT tab-separated federal and LADOT
extracts in the reference review. Native linear coordinates are EPSG:32611.
A route gets ONE daily budget. Never sum counts along the length of a road.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import struct

import numpy as np
from scipy.spatial import cKDTree

ROWS = 178399
POINTS = 2090316
PIN = "1c476e6e4d6938b27d0d8bd4fbbc278a67d025f358d27decda1851fb8d63b572"
OMIT = "6ce9665cb09ccf794e849d16d4599b6d2f7016c615fa2bca64c493c5720a6503"
WORDS = dict(zip(
    "AVENUE BOULEVARD ROAD STREET DRIVE LANE CIRCLE COURT HIGHWAY PARKWAY PLACE TERRACE WAY PLAZA TRAIL MOUNTAIN CANYON HEIGHTS HILLS CENTER EAST WEST NORTH SOUTH".split(),
    "AVE BLVD RD ST DR LN CIR CT HWY PKWY PL TER WAY PLZ TRL MTN CYN HTS HLS CTR E W N S".split()))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ",")


def clean(text):
    s = [WORDS.get(w, w) for w in re.findall(r"[0-9A-Z]+", text.upper())]
    # Require the road type. Preserve NORTH, SOUTH etc as names of their own.
    if len(s) > 2 and s[0] in ("N", "S", "W", "E"):
        s.pop(0)
    return " ".join(s)


def samples(ref):
    """Nodes every <=11 m. A tangent and an inventory index travel with each node."""
    sources = []
    starts, ends, index = [], [], []
    for row in rows(ref / "hpms2024.tsv"):
        if row["ACCESS_CONTROL"] == "1" or not row["ROAD_LABEL"]:
            continue
        w = clean(row["ROAD_LABEL"])
        if not w or row["FACILITY_TYPE"] not in ("1","2") or int(row["AADT"]) <= 0:
            continue
        p = np.fromstring(row["WKT"].partition("(")[2].partition(")")[0].replace(","," "),sep=" ").reshape(-1,2)
        starts.extend(p[:-1])
        ends.extend(p[1:])
        index.extend([len(sources)]*(len(p)-1))
        sources.append((int(row["OBJECTID"]),w,int(row["AADT"]),int(row["FACILITY_TYPE"]),
                        int(row["THROUGH_LANES"] or 0),int(row["SPEED_LIMIT"] or 0)))
    a = np.array(starts)
    d = np.array(ends)-a
    length = np.hypot(*d.T)
    n = np.ceil(length/11).astype("i4")
    ix = np.repeat(np.arange(len(a),dtype="i4"),n)
    frac = (np.arange(len(ix))-np.repeat(n.cumsum()-n,n)+0.5)/n[ix]
    return (a[ix]+frac[:,None]*d[ix], (d[ix]/length[ix,None]).astype("f4"),
            np.array(index,"i4")[ix],sources)


def register(g, ref, attrs, points):
    xy,tangent,section,sources = samples(ref)
    print("HPMS",len(xy),"sample locations",len(sources),"sections",flush=True)
    keys = {w:k+1 for k,w in enumerate(sorted({r[1] for r in sources}))}
    label = np.array([keys[x[1]] for x in sources],"i4")
    fac = np.array([x[3] for x in sources],"i4")
    tree = cKDTree(xy,compact_nodes=False)
    names = {int(r["osm_way"]):keys.get(clean(r["osm_name"]),0) for r in rows(g/"names.csv")}
    way = attrs.view("<u4")[:,0]
    tagged = np.array([names.get(k,0) for k in way.tolist()],"i4")
    outcome = np.full(len(points),-1,"i4")
    # Never force the nearest line at crossings. Require the same name and type,
    # parallel travel (axis modulo 180 degrees), sufficient overlap and no tie.
    # A single-direction record can only qualify on a one-way street.
    for begin in range(0,len(points)-1,32768):
        ii = np.arange(begin,min(begin+32768,len(points)-1),dtype="i4")
        att = points[ii,4] & 0xffffff
        ii = ii[(points[ii,3] != 0xffffffff) & (tagged[att]!=0) & ((attrs[att,12]&0x38)==0)]
        if not len(ii):
            continue
        att = points[ii,4]&0xffffff
        p = points[ii,:2]*0.1
        d = points[ii+1,:2]*0.1-p
        length = np.maximum(0.01,np.hypot(*d.T))
        u = d/length[:,None]
        dist,ix = tree.query(p+0.5*d,k=8,distance_upper_bound=20,workers=1)
        hit = ix < len(xy)
        ix[~hit] = 0
        sec = section[ix]
        cross = np.abs(u[:,0,None]*tangent[ix,1]-u[:,1,None]*tangent[ix,0])
        hit &= (tagged[att,None]==label[sec]) & (cross<=0.235)
        hit &= ((fac[sec]==2) | ((attrs[att,12,None]&1)!=0))
        hit &= (dist<=np.where((attrs[att,12,None]&1)!=0,17,12))
        score = np.where(hit,dist+15*cross,np.inf)
        sort = score.argmin(axis=1)
        b = np.arange(len(ii)),sort
        same_section = sec == sec[b][:,None]
        # Two close same-name solutions need a definite spatial advantage.
        ambiguous = ((~same_section)&hit&(score<=score[b][:,None]+1.1)).any(axis=1)
        ok = hit[b] & (~ambiguous) & (length>=2)
        outcome[ii[ok]] = sec[b][ok]
    return sources,outcome


def profiles(ref):
    # Equal-site weights avoid letting repeated count days dominate a weekend.
    records = list(rows(ref/"ladot-hour-shares.tsv"))
    out = []
    for group in ("residential_plan_local","all"):
        for days in ("MON_FRI","SAT_SUN"):
            q = sorted((int(r["hour_start_PT"]),float(r["equal_site_share"])) for r in records
                       if r["group"]==group and r["day"]==days)
            assert [h for h,w in q]==list(range(24))
            cumulative = np.cumsum([0]+[w for h,w in q])
            assert abs(cumulative[-1]-1)<1e-7
            out.append(np.rint(cumulative*1000000).astype("<u4"))
    return np.array(out,"<u4")


def median_pick(vals,weights):
    indices = vals.argsort(kind="stable")
    cut = weights[indices].cumsum()
    return indices[np.searchsorted(2*cut,cut[-1])]


def setup(g,ref,out):
    graph = g/"la-graph.bin"
    assert sha(graph)==PIN and sha(g/"optional-omit.bin")==OMIT
    data = np.memmap(graph,"u1","r")
    route = np.ndarray((ROWS,8),"<u4",data,1625060)
    pts = np.ndarray((POINTS,5),"<u4",data,7333828)
    at = np.ndarray((413802,16),"u1",data,49140148)
    source,idx = register(g,ref,at,pts)
    np.save(out/"matching.npy",idx)
    with (out/"sections.tsv").open("w") as f:
        csv.writer(f,delimiter="\t").writerows(source)
    print("mapped spans",int((idx>=0).sum()),flush=True)


def clocks(pts, routes, attr):
    # Nominal traversal at or below an explicit limit. Class speeds cover missing
    # postings. Keep time increasing on very short, quantised intervals.
    p = pts[:,4]&0xffffff
    grade = attr[p,8]
    speed = attr[p,11].astype("f8")
    fallback = np.array([0,15,32,40,48,55,64])[grade]
    speed = np.maximum(4,np.where(speed>0,speed*0.87,fallback))
    length = np.maximum(0,np.diff(pts[:,2].astype("i4"),append=0))
    time = np.rint(36*length/speed).astype("i8")
    offset = np.r_[0,np.cumsum(time[:-1])]
    offset -= np.repeat(offset[routes[:,0]],routes[:,1].astype("i4"))
    assert (offset>=0).all() and offset.max()<2**32
    where = np.flatnonzero((pts[:,4]>>24)&7)
    which = np.searchsorted(routes[:,0],where,side="right")-1
    keep = where>routes[which,0]
    where,which = where[keep],which[keep]
    kind = ((pts[where,4]>>24)&7)
    gate_type = np.where(kind&1,1,np.where(kind&2,2,3))
    # Associate opposed/crossing approaches at a common signal cluster. Use
    # road orientation, never traffic direction, to choose a half cycle.
    coord = pts[where,:2].astype("f8")*0.1
    d = coord-pts[where-1,:2]*0.1
    axis = np.abs(d[:,1])>np.abs(d[:,0])
    signals = np.flatnonzero(gate_type==1)
    parent = np.arange(len(coord))
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for aa,bb in cKDTree(coord[signals]).query_pairs(24,output_type="ndarray"):
        a,b = root(signals[aa]),root(signals[bb])
        parent[max(a,b)] = min(a,b)
    for i in signals:
        parent[i] = root(i)
    identities = pts[where[parent],:2].astype("i8")
    keys=(identities[:,0]*379+identities[:,1]*233)%95000
    mark = np.maximum(0,offset[where]-np.rint(3600*4.3/speed[where-1]).astype("i8"))
    # Neighbouring control nodes at the same junction can describe one stop.
    use = np.r_[True,(which[1:]!=which[:-1])|((pts[where[1:],2].astype("i8")-pts[where[:-1],2])>2000)]
    gates = np.zeros((len(where),3),"<u4")
    gates[:,0],gates[:,1]=mark,keys
    gates[:,2]=np.rint(speed[where-1]/0.36).astype("u4")+(gate_type<<16)+(axis.astype("u4")<<24)
    n = np.bincount(which[use],minlength=len(routes))
    assert n.max()<256
    return length,offset.astype("<u4"),n,gates[use]


def housing(g,data,routes):
    nodes = np.load(g/"nodes.npy",mmap_mode="r")
    edges = np.load(g/"edges.npy",mmap_mode="r")
    deg = np.bincount(edges["a"],minlength=len(nodes))+np.bincount(edges["b"],minlength=len(nodes))
    endpoints = np.loadtxt(g/"demand.csv",delimiter=",",usecols=(4,5),dtype="<u8",skiprows=1)
    ids = np.searchsorted(nodes["id"],endpoints)
    assert (nodes["id"][ids]==endpoints).all()
    dead = (deg[ids]<=1).any(axis=1)
    # Local trip estimates taper at dead ends and in isolated settlements.
    # Coverage is a proxy for a connected street grid, never a light source.
    length = routes[:,2]*0.01
    directory = np.ndarray((49153,),"<u4",data,128)
    hits = np.ndarray((357080,),"<u4",data,196740)
    density = np.diff(directory).astype("i4")
    strongest = np.zeros(len(routes),"i4")
    np.maximum.at(strongest,hits,np.repeat(density,density))
    reach = np.clip((strongest-2)/14,0,1)
    support = np.minimum(1.0,0.24+length/680)*(0.04+0.96*reach)
    return dead, support


def screen_offsets(g, out, routes, source, link):
    """HPMS normal cuts on original OSM axes, before pavement snapping."""
    evidence = Path(__file__).with_name("la_local_offsets.tsv")
    # Keys are specific to the graph and registration. Check --resume too.
    if (sha(g/"la-graph.bin") != PIN or sha(g/"optional-omit.bin") != OMIT
            or sha(out/"matching.npy") != "f766def3898b1dea56c7b0c05b9fe2fd6aa9713e1768386d53fd8289ad61a12d"
            or sha(out/"sections.tsv") != "c1baddd0cdc37f3d5db71691d200c23f4e3cc2c50a45d02402d6f66917c47f0b"
            or sha(evidence) != "8773bd2ec74de532b94ed1f3a7c34a35467739321d3a7ca7353cc8d1595c2c0a"):
        raise ValueError("Regenerate overlap evidence for this LST1 and HPMS registration")
    # Opposing contenders for one-way sources, parallel contenders for two-way.
    # Require a full admission-length overlap and a clear margin on raw axes.
    for pair in rows(evidence):
        for far, near in (("a","b"), ("b","a")):
            first, n, length = map(int, routes[int(pair["route_"+far]), :3])
            if (int(pair["common_cm"]) < max(3500, length/4)
                    or int(pair["raw_"+far+"_cm"]) <= 1200
                    or int(pair["raw_"+near+"_cm"]) > 600):
                continue
            local = link[first:first+n-1]
            valid = np.flatnonzero(local >= 0)
            disputed = [int(x) for x in pair["oids_"+far].split(",")]
            local[valid[np.isin(source[local[valid],0], disputed)]] = -1


def compute(g,ref,out):
    data = np.memmap(g/"la-graph.bin","u1","r")
    routes = np.ndarray((ROWS,8),"<u4",data,1625060)
    pts = np.ndarray((POINTS,5),"<u4",data,7333828)
    attr = np.ndarray((413802,16),"u1",data,49140148)
    source = np.loadtxt(out/"sections.tsv",delimiter="\t",usecols=(0,2,3,4,5),dtype="i8")
    link = np.load(out/"matching.npy")
    omit = np.unpackbits(np.fromfile(g/"optional-omit.bin","u1"),bitorder="little")[:ROWS]>0
    distance,offset,controls,gates = clocks(pts,routes,attr)
    dt = offset[routes[:,0]+routes[:,1]-1]
    dead,support = housing(g,data,routes)
    a = attr[routes[:,3]]
    rank = a[:,8].astype("i4")
    one = (a[:,12]&1)!=0
    tag = a[:,10].astype("i4")
    inferred = np.where(one,a[:,9],a[:,9]//2)
    available = np.where(tag>0,tag,inferred)
    count = np.where(available>0,available,1)
    total = np.array([0.,85,778,2970,12511,27406,27406])[rank]
    # The LA reference includes 243 residential street sides. These are count
    # sites, not an unbiased census of every driveway or unpaved spur.
    housing_weight = np.where(dead,np.minimum(0.34,routes[:,2]/105000),1.0)
    share = np.where(rank<=2,support*housing_weight, np.where(rank==3,0.42+0.58*support,1.0))
    share *= np.where((a[:,12]&32)!=0,0.18,1.0)
    budget = np.maximum(1,np.rint(total*share/2)).astype("i4")
    station = np.zeros(ROWS,"<u4")
    # A long path can change names or cross a split in state reporting.
    # Match its primary named road independently of short approaches.
    label = [line.split("\t")[1] for line in (out/"sections.tsv").read_text().splitlines()]
    names = {w:i+1 for i,w in enumerate(sorted(set(label)))}
    normalized = np.array([names[w] for w in label],"i4")
    way = {int(row["osm_way"]):names.get(clean(row["osm_name"]),0) for row in rows(g/"names.csv")}
    attr_name = np.array([way.get(int(x),0) for x in attr.view("<u4")[:,0]],"i4")
    screen_offsets(g, out, routes, source, link)
    # Consecutive OSM ways often share a name. Select by cumulative distance
    # within the journey instead of accepting only the longest individual way.
    possible = np.add.reduceat(distance*(link>=0),routes[:,0]) >= 0.25*routes[:,2]
    for rid in np.flatnonzero(possible):
        i, n = routes[rid,:2]
        window = slice(i,i+n-1)
        labels = attr_name[pts[window,4]&0xffffff]
        values, group = np.unique(labels,return_inverse=True)
        lengths = np.bincount(group,weights=distance[window])
        main = lengths.argmax()
        local = link[window]
        # Resolve near ties only between two known names with actual matches.
        # Retry the graph's dominant road only if the longer name fails coverage.
        if len(values) == 2 and values[0] != 0:
            other = 1 - main
            if values[other] == attr_name[routes[rid,3]] and lengths[other] >= 0.9*lengths[main]:
                covered = np.bincount(group, weights=distance[window]*(local >= 0))
                if 0 < covered[main] < max(3500, routes[rid,2]/4) <= covered[other]:
                    main = other
        local[normalized[local] != values[main]] = -1
    match = np.add.reduceat(distance*(link>=0),routes[:,0])
    eligible = (match>=np.maximum(3500,0.25*routes[:,2])) & ~omit & (rank>1) & ((a[:,12]&32)==0)
    for r in np.flatnonzero(eligible):
        first,num,length,_=routes[r,:4]
        p = slice(first,first+num)
        use = link[p]>=0
        ids = link[p][use]
        weights = distance[p][use]
        # A weighted median over the route's matched travel selects a single
        # representative cross section. Two-way sources share the same budget.
        select = median_pick(source[ids,1]/source[ids,2],weights)
        oid,daily,fac,lanes,_ = source[ids[select]]
        proposed = int(count[r])
        if tag[r]==0 and lanes>0:
            proposed = max(1,lanes//fac)
        # Short, low-priority streets occasionally inherit a much busier
        # same-name arterial. Exclude extreme transfers and incompatible
        # section/lane pairings. Keep the modeled estimate and flag the hold.
        if (rank[r]<=2 and (daily/fac>2500 or match[r]<0.6*length)):
            continue
        # Some one-way observations report volumes inconsistent with the
        # number of through lanes. Flag them for review before admission.
        observed_lanes = max(1,lanes//fac) if lanes>0 else proposed
        if daily>17000*min(5,proposed,observed_lanes)*fac:
            continue
        station[r] = oid
        i = int(first)+int(np.flatnonzero(use)[select])
        d = pts[i+1,:2].astype("i8")-pts[i,:2]
        sign = d[abs(d).argmax()]>0
        budget[r] = (daily+int(sign))//2 if fac==2 else daily
        # An undivided section reports total lanes across both directions.
        count[r] = proposed
    count=np.clip(count,1,5)
    # Suppress known duplicate pavement entries from the independent topology audit.
    budget[omit] = 0
    assert budget.max()<100000
    print("schedules",np.count_nonzero(budget),"longest ms",dt.max(),"max gates",controls.max(),
          "signals/stops/yields",np.bincount((gates[:,2]>>16)&255),flush=True)
    table = np.empty((ROWS,5),"<u4")
    table[:,0] = budget
    table[:,1] = dt
    table[:,2] = np.cumsum(controls)-controls
    table[:,3] = controls+(count<<8)+(rank<<16)+(dead.astype("i4")<<24)
    table[:,4] = station
    assert np.all(dt>=1)
    prof = profiles(ref)
    # Guard table carries byte offsets. Runtime verifies CRC and graph identity.
    header = np.zeros(16,"<u4")
    header[:8] = (0x3144414c,1,0xdeb92b8f,ROWS,POINTS,len(gates),64,64+prof.nbytes)
    header[8] = header[7]+table.nbytes
    header[9] = header[8]+offset.nbytes
    header[10] = header[9]+gates.nbytes
    with (out/"la-demand.bin").open("wb") as f:
        for b in (header,prof,table,offset,gates):
            f.write(b.tobytes())
        assert f.tell()==header[10]
    np.savetxt(out/"models.tsv",np.stack([np.arange(ROWS),rank,station,budget,count,controls,dt,match,routes[:,2],dead,omit],axis=1),
               delimiter="\t",header="route\trank\trepresentative_hpms_oid\tdirectional_daily\tstreams\tcontrols\trunning_ms\tmatched_cm\tlength_cm\tdead_end\thold",comments="",fmt="%d")
    report={"bytes":int(header[10]),"sha256":sha(out/"la-demand.bin"),"header":header.tolist(),"tiers":[]}
    for k in range(1,7):
        used = (rank==k)&(budget>0)
        report["tiers"].append(dict(rank=k,served=int(used.sum()),observed_section=int((used&(station>0)).sum()),
            daily=np.percentile(budget[used],[0,25,50,75,99,100]).tolist(),
            max_hour_per_lane=float(round((budget[used]/count[used]).max()*0.09,1))))
    (out/"models.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)

if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("graph",type=Path)
    arg.add_argument("ref",type=Path)
    arg.add_argument("output",type=Path)
    arg.add_argument("--resume",action="store_true")
    args=arg.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    if not args.resume:
        setup(args.graph,args.ref,args.output)
    compute(args.graph,args.ref,args.output)
