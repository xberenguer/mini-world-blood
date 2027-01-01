"""Small offline sports-ground registrations for the December 26, 2026 Nevada cut.

Use the matched public map files and OSM PBF. No fetches or rendering.
Keep intermediate geometry in a temporary directory outside the repository.
"""
import os
for key in ("OSMIUM_POOL_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
            "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["PROJ_NETWORK"] = "OFF"

import argparse
import gzip
import json
from pathlib import Path
import struct
import tempfile

import numpy as np
import osmium as osm
import shapely as sh
from shapely.geometry import LineString, Polygon, box, mapping, shape

# Native cells. The west and north origins put (0,0) of each local
# rectangle at a two-cell SUN1 or BSN1 corner.
SITES = {
    196803552: ("Chaparral", 2757, -1142, 48, 54, 19),
    134658197: ("Eldorado", 1862, -3004, 56, 56, 19),
    131448228: ("Rhodes", -6792, -1944, 80, 76, 2),
    134611523: ("Arbor", -6996, -2188, 60, 56, 19),
    133899849: ("Boyd", 5504, -1536, 96, 72, 19),
}
STAMP = "2026-12-26T21:21:21Z"


def project(lon, lat):
    e = (lon + 115.1728) * 90000.
    n = (lat - 36.1142) * 111000.
    return 830.8245 + .277079 * e - .267761 * n, 513.8031 - .186376 * e - .195327 * n


def extract(pbf, tmp):
    """Read complete local ways with the same coordinate precision as strip_xy."""
    wanted = ("building", "building:part", "highway", "surface", "landuse",
              "landcover", "leisure", "amenity", "natural", "sport", "man_made",
              "barrier", "waterway", "parking", "aeroway")
    keep = wanted + ("height", "building:levels", "name", "width", "service",
                     "lanes", "oneway", "tunnel", "bridge", "tourism", "area", "layer",
                     "addr:street", "addr:housenumber")
    windows = [box(x - 4, y - 4, x + w + 4, y + h + 117)
               for _, x, y, w, h, _ in SITES.values()]
    result = {}
    with osm.io.Reader(str(pbf), osm.osm.NOTHING) as rd:
        if rd.header().get("osmosis_replication_timestamp") != STAMP:
            raise ValueError("expected Nevada cut 1798320081")
    with tempfile.TemporaryDirectory(dir=tmp) as scratch:
        idx = osm.index.create_map("sparse_file_array," + str(Path(scratch) / "locations"))
        loc = osm.NodeLocationsForWays(idx)
        loc.ignore_errors()
        with osm.io.Reader(str(pbf), osm.osm.NODE) as rd:
            osm.apply(rd, loc)
        ways = osm.FileProcessor(str(pbf), osm.osm.WAY)
        for way in ways.with_filter(osm.filter.KeyFilter(*wanted)).with_filter(loc):
            if len(way.nodes) < 2 or not way.nodes[0].location.valid():
                continue
            a = way.nodes[0]
            u, v = project(a.lon, a.lat)
            # The local captures derive from small ways. Keep distant starts
            # for long, through-going roads and enclosing land polygons.
            if len(way.nodes) < 50 and not any(
                    abs(u-x) < w+600 and abs(v-y) < h+600
                    for _, x, y, w, h, _ in SITES.values()):
                continue
            pts = [project(n.lon, n.lat) for n in way.nodes if n.location.valid()]
            if len(pts) != len(way.nodes):
                continue
            geom = (Polygon(pts) if way.is_closed() and len(pts) >= 4 else LineString(pts))
            if not geom.is_valid:
                geom = sh.make_valid(geom)
            if not any(geom.intersects(g) for g in windows):
                continue
            tags = {k:v for k,v in way.tags if k in keep}
            result[way.id] = (tags, mapping(geom))
    return result


def source(pbf, tmp, cache):
    if cache is not None and cache.exists():
        with gzip.open(cache, "rt") as f:
            record = json.load(f)
            if record["stamp"] != STAMP:
                raise ValueError("wrong source edition")
            data = record["ways"]
    else:
        data = extract(pbf, tmp)
        if cache is not None:
            with gzip.open(cache, "wt", compresslevel=2) as f:
                json.dump({"stamp": STAMP, "ways": data}, f, separators=(",", ":"))
    ways = {int(k): (t, shape(g)) for k, (t, g) in data.items()}
    if not SITES.keys() <= ways.keys():
        raise ValueError("incomplete site cache, regenerate from the matched PBF")
    for oid in (488166717,1039167197):
        if ways[oid][0].get("oneway")!="yes":
            raise ValueError("Grand Teton registration changed or cache predates direction tags")
    return ways



# Matched structural surfaces and the actual inner pitch controls.
PITCHES = {196803552: (1087634372,), 134658197: (1013396328,1180138304),
           131448228: (134611542,134611563),134611523:(1173828000,),
           133899849:(133899838,)}
# Day/night material estimates use the existing local athletics palette,
# without floodlights, static shades or inferred stripes.
PALETTE = {
    "margin": (0xbb9e85,0x342c36),
    "campus": (0xb4a18a,0x342e38),
    "outfield": (0x5a754e,0x0a171c),
    "turf": (0x517651,0x09171d),
    "infield": (0xa47658,0x201e2c),
    "park": (0x6b8050,0x101d22),
    "paved": (0xa89788,0x302b37),
    "road": (0x5b4b4a,0x1c1b2a),
    "street": (0x706160,0x21202d),
    "curb": (0xcbab96,0x34303a),
    "left": (0xdbb577,0x37313a),
    "right": (0xe0ccbb,0x393540),
    "dash": (0xc5b0a5,0x352f36),
    "court": (0x69796c,0x132027),
    "wall": (0xb49c90,0x24222e),
    "roof": (0xdbc8b5,0x373341),
}


def field(geom, x, y):
    sh.prepare(geom)
    return sh.contains_xy(geom, x, y)


def taps(mask):
    h,w = mask.shape
    return mask.reshape(h//2,2,w//2,2).transpose(0,2,1,3).reshape(h//2,w//2,4)


def bits(mask):
    return (taps(mask).astype("u1") * [1,2,4,8]).sum(axis=-1).astype("u1")


def tile_max(half):
    h,w = half.shape
    return half.reshape(h//4,4,w//4,4).max(axis=(1,3))


def project_height(z):
    """Front-to-back column test from maplight and roofbake, including walls."""
    out = np.full(z.shape,255,dtype="u1")
    limit = np.full(z.shape[1],len(z),dtype="i4")
    for j in range(len(z)-1,-1,-1):
        top = j-z[j].astype("i4")
        i = np.flatnonzero((top<limit) & (top>=0))
        out[top[i],i] = z[j,i]
        limit = np.minimum(limit,top)
    return out


def height(oid,t):
    # The U-shaped stadium building remains at its existing imported
    # height. No survey here supports changing the stand's elevation.
    if oid==695591984:
        assert t.get("building")=="stadium"
        return 19
    if t.get("building","no")=="no":
        return 0
    if "height" in t or "building:part" in t:
        raise ValueError(f"resurvey unexpected building {oid}")
    levels = int(t.get("building:levels",0))
    metres = (levels*35+5)//10 if levels else 4+oid%6
    return (metres*55+50)//100


def restore_roads(ways, uid, x, y, paint):
    """Displaced stadium tops hid pieces of three through streets.

    Reuse maproads.blood round caps, casing order, width defaults and
    chainage on the original OSM ways. Use survey road tones, no lights.
    Coordinates and distance here are in the importer's half-cell units.
    """
    routes = {
        196803552: (14310836,14323220),
        134658197: (1315290942,650732466),
        131448228: (1416168899,14317270),
        134611523: (488166717,1039167197),
        133899849: (271345002,573721137,573721140),
    }
    for layer in ("service","residential","road"):
        for casing in (True,False):
            for oid in routes[uid]:
                tag,g=ways[oid]
                road=tag["highway"]
                if road in ("secondary","tertiary"):
                    road="road"
                if road!=layer:
                    continue
                lanes=int(tag.get("lanes",3 if tag.get("oneway")=="yes" else 4))
                width,edge={"service":(5,.5),"residential":(8,1.75),"road":(4*lanes+1,2.5)}[road]
                radius=.323*width
                r=radius+(edge if casing else 0)
                offset=0.
                for (a,b),(c,d) in zip(g.coords,g.coords[1:]):
                    size=2*np.hypot(c-a,d-b)
                    if size<.01:
                        continue
                    start=offset
                    offset+=size
                    if (min(a,c)>x.max()+r/2 or max(a,c)<x.min()-r/2 or
                            min(b,d)>y.max()+r/2 or max(b,d)<y.min()-r/2):
                        continue
                    u,v=2*(c-a)/size,2*(d-b)/size
                    cross=2*(u*(y-b)-v*(x-a))
                    along=2*(u*(x-a)+v*(y-b))
                    cap=np.maximum(0,np.maximum(-along,along-size))
                    inside=cross**2+cap**2<=r*r
                    if casing:
                        paint(inside,"curb")
                    elif road!="road":
                        paint(inside,"street")
                    else:
                        paint(inside,"road")
                        step=2*radius/lanes
                        lane=(cross+radius)/step
                        dash=(start+np.maximum(0,along)).astype("i4")%11<4
                        paint(inside&dash&(np.abs(np.rint(lane)-lane)*step<.44),"dash")
                        rim=inside&(radius-np.abs(cross)<.74)
                        paint(rim&(cross<0),"left")
                        paint(rim&(cross>=0),"right")


def ground_surface(ways, uid, x, y, footprint, projected):
    """Preserve the map's other pitches, footways and pavement at the edge."""
    result = np.zeros(projected.shape,dtype="u1")
    palette = list(PALETTE)
    def paint(mask,name):
        result[mask] = palette.index(name)
    def mark(oid,mat):
        paint(field(ways[oid][1],x,y),mat)
    if uid==196803552:
        # The smaller pitch is the clay sector within this diamond.
        paint(footprint,"outfield")
        mark(1087634372,"infield")
        mark(371296018,"margin")
        mark(196803566,"outfield")
        for oid in (196803723,196808496):
            mark(oid,"paved")
    elif uid==134658197:
        mark(1178249379,"park")
        mark(1013396328,"turf")
        mark(1180138304,"infield")
        mark(1180138305,"park")
        mark(1180138306,"park")
        mark(1013396331,"paved")
        mark(1180138313,"paved")
        for oid in range(1013396318,1013396324):
            mark(oid,"court")
    elif uid==134611523:
        mark(1173828000,"outfield")
        mark(134611577,"outfield")
        mark(1545248193,"paved")
    elif uid==133899849:
        mark(133899838,"outfield")
    else:
        # No support for turning the entire school property into a lawn.
        paint(footprint,"campus")
        mark(1416168837,"park")
        for oid in (1567732465,1567732466,1567732473,1567732472,1567732459):
            mark(oid,"paved")
        for oid in PITCHES[uid]:
            mark(oid,"infield")
        for oid in (1567732467,1567732485,1567732479,1567732480,1567732481):
            tag,g=ways[oid]
            paint(field(g.buffer(.323),x,y),"street" if tag.get("surface")=="asphalt" else "paved")
    restore_roads(ways,uid,x,y,paint)
    paint(projected==255,"wall")
    paint((projected!=0)&(projected!=255),"roof")
    return result


def geometry(ways,uid):
    name,left,top,w,h,old = SITES[uid]
    t,g = ways[uid]
    assert t.get("leisure")=="stadium" and not t.get("building") if old==19 else (
        t.get("amenity")==t.get("building")=="school" and
        all(t[key]==ways[1158818252][0][key] for key in ("addr:housenumber","addr:street")))
    for oid in PITCHES[uid]:
        assert ways[oid][0].get("sport")==("american_football" if uid in (134611523,133899849) else "baseball")
    # Include foreground buildings before cropping back to the receiver.
    y,x=np.ogrid[:2*h+32,:2*w]
    x=left+x*.5-.25
    y=top+y*.5-.25
    base=field(g,x,y)
    keep=np.zeros(base.shape,"u1")
    for k,(tag,p) in ways.items():
        if k==uid or not p.area or not p.intersects(box(left-.5,top-.5,left+w,top+h+16)):
            continue
        if tag.get("building","no")=="no":continue
        z=height(k,tag)
        assert 0<z<16 or (uid==133899849 and k==695591984 and z==19)
        a=field(p,x,y)
        keep[a]=np.maximum(keep[a],z)
    prior=np.maximum(keep,base.astype("u1")*old)
    if uid==133899849:
        # The venue and the explicit stadium building share an outer
        # edge. Only the former closes across the actual field. Prove
        # that no changed roof sample can spill over the northern seam.
        stand=ways[695591984][1]
        pitch=ways[133899838][1]
        assert g.covers(pitch) and stand.disjoint(pitch)
        assert not np.any((prior[:19]!=keep[:19]) & (prior[:19]==19))
    after=project_height(keep)[:2*h]
    before=project_height(prior)[:2*h]
    footprint=base[:2*h]
    surface=ground_surface(ways,uid,x,y[:2*h],footprint,after)
    return dict(info=SITES[uid],before=before,after=after,grade=footprint,ink=surface,
                z0=tile_max(prior[:2*h]),z1=tile_max(keep[:2*h]),
                change=(taps(before)!=taps(after)).any(axis=2))


def read_basemap(data,folder):
    """Small read-only windows of the two validated map formats."""
    name,left,top,w,h,old=data["info"]
    if name=="Chaparral":
        shape0=(1664,4224)
        offset=32
        y=top+1664;x=left+867
        assert x%2==y%2==0
        a=np.memmap(folder/"north.bin","<u4","r",offset=offset,shape=shape0)
        raw=a[y:y+h,x:x+w].copy()
        sun=np.memmap(folder/"sun.bin","u1","r",offset=32,shape=(2432,2880,2))
        data["heights"]=sun[y//2:y//2+h//2,x//2:x//2+w//2,0].copy()
        data["open"]=sun[y//2:y//2+h//2,x//2:x//2+w//2,1].copy()
        data["mask"]=(raw>>24).astype("u1")
        return
    with (folder/"basin.bin").open("rb") as f:
        assert f.read(8)==struct.pack("<4sI",b"BSN1",1798320081)
        f.seek(64)
        raw=np.frombuffer(f.read(8192),"<u4")
        data["colors"]=np.column_stack((raw>>16,(raw>>8)&255,raw&255)).astype("i4")
        ix=(left+18944)//256;iy=(top+10752)//256
        f.seek(8256+4*(ix+iy*128))
        at,=struct.unpack("<I",f.read(4))
        assert (ix,iy,at) in ((81,30,102950592),(47,34,129309312),(46,33,128228592),
                              (95,36,195178896))
        f.seek(at)
        header=f.read(3152)
        high,count=struct.unpack_from("<HH",header)
        assert high>0 and count==1024
        data["offset"]=at
        z=np.frombuffer(f.read(16384),"u1").reshape(128,128)
        i,j=left%256,top%256
        data["heights"]=z[j//2:j//2+h//2,i//2:i//2+w//2].copy()
        after=z.copy()
        after[j//2:j//2+h//2,i//2:i//2+w//2]=data["z1"]
        assert after.max()==(19 if name=="Boyd" else 5) and z.max()==high
        rank=np.frombuffer(header,"<u2",1024,8)
        assert np.array_equal(rank,np.arange(1,1025))
        a=np.frombuffer(f.read(196608),"u1").reshape(32,32,8,8,3)
        a=a.transpose(0,2,1,3,4).reshape(256,256,3).astype("i4")
        data["words"]=(a @ np.array([1,256,65536]))[j:j+h,i:i+w].copy()
        data["mask"]=((data["words"]>>20)==3).astype("u1")


def sites(ways,folder):
    for uid in SITES:
        data=geometry(ways,uid)
        read_basemap(data,folder)
        yield uid,data



def code(values):
    h=14695981039346656037
    for v in values:
        h=((h^int(v))*1099511628211)&((1<<64)-1)
    return h


def receivers(quarter):
    word=taps(quarter).astype("<u4") @ np.array([1,256,65536,16777216],"<u4")
    return np.where(word==0xffffffff,0,word)


def north_check(d,folder):
    _,x,y,w,h,_=d["info"]
    face=receivers(d["before"])
    new=receivers(d["after"])
    # RFS1 is sparse and does not contain cells made only of wall.
    records=np.memmap(folder/"roof-sun.bin","<u4","r",offset=32,shape=(5487775,2))
    start=(y+1664)*5760
    band=records[(records[:,0]>=start)&(records[:,0]<start+h*5760)]
    u=band[:,0]%5760
    band=band[(u>=867+x)&(u<867+x+w)]
    raw=np.zeros((h,w),"<u4")
    raw[band[:,0]//5760-(1664+y),band[:,0]%5760-(867+x)]=band[:,1]
    assert np.array_equal(raw,face)
    assert np.array_equal(bits(d["before"]>0),d["mask"])
    assert np.array_equal(bits(d["mask"]==0),d["open"])
    assert np.count_nonzero(face)>np.count_nonzero(new)
    # Hash the north mask and roof quarter words in row-major order,
    # then each SUN1 height / clear pair. Independent of face order.
    shape=face.astype("u8")|(d["mask"].astype("u8")<<32)
    solar=d["heights"].astype("u2")|(d["open"].astype("u2")<<8)
    # A disposable overview reloads the original cover, leaving the
    # installed SUN1 and RFS1 corrections in place. Match that state too.
    restored=new.astype("u8")|(d["mask"].astype("u8")<<32)
    clear=bits(bits(d["after"]>0)==0)
    fixed=d["z1"].astype("u2")|(clear.astype("u2")<<8)
    return (code([*shape.ravel(),*solar.ravel()]),
            code([*restored.ravel(),*fixed.ravel()]))


def rgb(c):
    return [c>>16,c>>8&255,c&255]


def packed(c):
    return int(c[0])*65536+int(c[1])*256+int(c[2])


def materials(d):
    # At the perimeter the footprint can straddle four different surfaces.
    # Match the same (left vertical pair, right vertical pair) average.
    colors=np.array([[rgb(a),rgb(b)] for a,b in PALETTE.values()],dtype="i4")
    ink=taps(d["ink"])
    taps_rgb=colors[ink]
    mean=((taps_rgb[:,:,0]+taps_rgb[:,:,2])//2+(taps_rgb[:,:,1]+taps_rgb[:,:,3])//2)//2
    # Kind 1 is ordinary finished ground. Never set BSN1's old glow tag
    # even at the edge of a path. A single visible roof quarter reserves it.
    return mean,np.where(bits(d["after"]>0)>0,3,1)


def compact(values,bits_per):
    width=64//bits_per
    words=[]
    for first in range(0,len(values),width):
        words.append(sum(int(n)<<(i*bits_per) for i,n in enumerate(values[first:first+width])))
    return words


def array(name,items,bits=64):
    # Short constant tables can be addressed without allocating or parsing
    # a new data file on either desktop.
    count=6 if bits==64 else 10
    out=[f"const {name}:[u{bits};{len(items)}]=["]
    for k in range(0,len(items),count):
        out.append("    "+",".join(f"0x{int(q):0{bits//4}x}" for q in items[k:k+count])+
                   ("," if k+count<len(items) else "]"))
    return "\n".join(out)


def palette_index(colors,target):
    error=np.sum((colors-target)**2,axis=1)
    return int(error.argmin())


def tables(d):
    name,x,y,w,h,z=d["info"]
    assert np.array_equal(d["heights"],d["z0"])
    assert np.array_equal(d["mask"]>0,bits(d["before"]>0)>0)
    assert np.all(d["mask"][d["change"]]>0)
    assert np.count_nonzero(d["z1"]==19)==(658 if name=="Boyd" else 0)
    old,new=d["z0"],d["z1"]
    # Value 0 means unchanged, 1 means clear, 2..15 lower the tile.
    cast=np.where(old==new,0,new+1)
    assert np.all(old[cast!=0]==z) and cast.max()<=15
    mat,kind=materials(d)
    face=receivers(d["after"])
    bits_after=bits(d["after"]>0)
    ids=np.zeros((h,w),dtype="u1")
    inks=[0];receivers_out=[0];seen={}
    for j,i in zip(*np.nonzero(d["change"])):
        dy,nt=mat[j,i]
        if name=="Chaparral":
            ink=packed(dy)|(packed(nt)<<24)|(int(bits_after[j,i])<<48)
            item=(ink,int(face[j,i]))
        else:
            # Quantization uses the fixed BSN1 palette and deterministic
            # local grain only. Never sample a cast or the old stadium ink.
            v=((int(i)*1553+int(j)*2581+int(i//3)*3271+int(j//2)*4787)&65535)
            delta=((v^(v>>5))%5-2)*4
            day=palette_index(d["colors"][:1024],dy+delta)
            night=palette_index(d["colors"][1024:],nt+delta//4)
            word=day|(night<<10)|(int(kind[j,i])<<20)
            item=(word,0)
        if item not in seen:
            seen[item]=len(inks)
            inks.append(item[0]);receivers_out.append(item[1])
        assert seen[item]<256
        ids[j,i]=seen[item]
    return ids,cast,inks,receivers_out


def export(ways,folder):
    lines=["namespace projector","",
           "// Generated by tools/terrain/diamonds/ground.py. OpenStreetMap",
           "// contributors, Nevada 1798320081 (ODbL). Indexed materials and",
           "// replacement caster heights only. No fixed shadows or source image.",""]
    for uid,d in sites(ways,folder):
        name,x,y,w,h,z=d["info"]
        ids,cast,inks,receivers_out=tables(d)
        change=d["change"]
        prefix="DIA_"+name.upper()
        if name=="Boyd":
            # Verify the full rim above. Register only its central opening.
            ids=ids[8:56,22:78]
            cast=cast[4:28,11:39]
            x,y,w,h=x+22,y+8,56,48
            assert np.count_nonzero(ids)==change.sum()==921
            assert np.count_nonzero(cast)==np.count_nonzero(d["z0"]!=d["z1"])==198
        lines += [f"// w{uid} at ({x}, {y}), {w} by {h}.",
                  array(prefix+"_CELLS",compact(ids.ravel(),8)),
                  array(prefix+"_Z",compact(cast.ravel(),4)),
                  array(prefix+"_INK",inks,64 if name=="Chaparral" else 32)]
        if name=="Chaparral":
            stamp,replay=north_check(d,folder)
            lines += [array(prefix+"_FACES",receivers_out,32),
                      f"const DIA_CHAPARRAL_STAMP:u64=0x{stamp:016x}",
                      f"const DIA_CHAPARRAL_REPLAY:u64=0x{replay:016x}"]
        lines.append("")
        print(name,"surfaces",int(change.sum()),"cleared",int(np.sum(change&(bits(d["after"]>0)==0))),
              "caster changes",np.count_nonzero(cast),"palette",len(inks))
    return "\n".join(lines)


def main():
    if not __debug__:
        raise SystemExit("Survey registration requires Python assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf",type=Path)
    parser.add_argument("maps",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--cache",type=Path,help="Optional private filtered OSM cache outside the repo")
    parser.add_argument("--check",action="store_true",help="Compare the generated constants without writing")
    args=parser.parse_args()
    ways=source(args.pbf,None,args.cache)
    result=export(ways,args.maps)
    if args.check:
        if args.output.read_text()!=result:
            raise SystemExit("the derived geometry differs from the supplied registration")
    else:
        args.output.write_text(result)


if __name__=="__main__":
    main()
