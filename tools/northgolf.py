"""Rebuild the registered Country Club ground mask, offline.

OSMIUM_POOL_THREADS=1 python -IB tools/northgolf.py SURVEY
Use --emit to write only the Blood data helper to stdout. No location index,
raster generation, network, runtime map changes or edits to the survey.
Geometry © OpenStreetMap contributors, ODbL 1.0, Nevada 2026-12-26.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
from math import ceil
from pathlib import Path
import struct
import sys


PINS = {
    "nevada-latest.osm.pbf": "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25",
    "north.bin": "b18a7acfe57b28807954fe38f70a2de6f34a3729fff81b392aefd9f1adb01d6d",
}
# The two releases share all northern cover bits and course repairs.
SUNS = {
    "8f9269c2b85595ce5b3673269b1b544e32c82b3d8b81f6383184ee4a4a2ef0dc": (21157920, 0xabbfab60),
    "d1c777b9809fc24ebb6658866bb61b2df0fc88cab52f58324ca83c361e3f1d23": (21286236, 0xd8946b68),
}
CLUB, FESTIVAL = 1809892, 117684178
FAIRWAYS = {18140931, 19958273, 19958274, 19958277, 19958279, 19958280, 19958283,
            19958285, 19958286, 19958287, 19958288, 19958289, 19958290, 19958291,
            19958292, 19958293, 19958294, 19958295}
# Complete closed ways in this pinned extract, including the practice range
# and the existing sand, mud and water surfaces used as exclusion controls.
SAND = {134657839, 134657847, 134657851, 134658242}
MUD = {134658639, 1322298719}
WATER = {134124146, 134124150, 134124151, 134124152, 134124154, 134124158,
         134124159, 134124162, 134678852}
CARTS = {134124147, 134124148, 134124149, 134124161, 134124163, 134124164, 134124165,
         134124523, 134124527, 134125109, 134125111, 134125112, 134125114, 134125117}
BUNKERS = {134000000 + n for n in (
    580861,580862,580863,580865,580871,580875,580876,580882,580883,580885,580888,
    580891,580892,580893,580894,580895,580896,580897,580899,580901,580902,
    581031,581032,581033,581034,581036,581038,581040,581041,581042,581060,581061,
    581062,581063,581064,581951,581954,581959,581960,581964,581966,581968,581972,
    582614,582616,582618,582620,582622,657840,657841,657842,657843,657844,657845,
    657846,657848,657849,657850,657852,657853,658231,658234,658236,658237,658238,
    658239,658240,658241,658243,658244,658245,658246,658247,658248,658456,658457,
    658458,658459,658460,658461,658462,658640,658641,658642,658643,658644,658645,
    658646,658647)}
GREENS = {1322292951,1322297590,1322322029,1322330761,1322351495,1322354983,
          1322367845,1322370943,1322431010,1322433949,1322435625,1322441175,
          1322442859,1322590449,1322608868,1322621241,1322636695,1322636700}
TEES = {start+i for start in (
    1322292952,1322297591,1322313078,1322322030,1322330762,1322351496,
    1322354984,1322367846,1322370944,1322431011,1322433945,1322435621,
    1322441176,1322442860,1322608869,1322621242,1322636696,1322636701)
        for i in range(4)} | {1322354988}
RANGE = 134673375
SINGLE = 134659000


def require(test, message):
    if not test:
        raise ValueError(message)


def project(loc):
    # Same integer decimicrodegrees, then same evaluation order as map_nodes.
    e = (loc.x * 1e-7 + 115.1728) * 90000
    n = (loc.y * 1e-7 - 36.1142) * 111000
    return (830.8245 + .277079*e - .267761*n, 513.8031 - .186376*e - .195327*n)


def check_maps(root):
    # The digests cover complete files. Also verify the loader constants that
    # the in-memory pass can see without keeping a second copy of the input.
    with (root/"north.bin").open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == PINS["north.bin"], "Unexpected north.bin")
        f.seek(0)
        require(struct.unpack("<6IQ", f.read(32)) ==
                (0x4e4c574d, 2, COLS, -TOP, 768, 1536, 1798320081), "MWLN header")
        f.seek(32+8*PLANE)
        require(f.read(5) == struct.pack("<I", 0x63585817), "MWLN trailer")
    with (root/"sun.bin").open("rb") as f:
        magic,stamp,_,crc = struct.unpack("<4I", f.read(16))
        require((magic,stamp,crc) == (0x314e5553,1798320081,0x63585817), "SUN1 header")
        f.seek(0)
        digest = file_digest(f, "sha256").hexdigest()
        require(digest in SUNS, "Unexpected sun.bin")
        size, crc = SUNS[digest]
        f.seek(size-4)
        require(f.read(5) == struct.pack("<I", crc), "SUN1 trailer")
    return digest


def source(root):
    import osmium
    check_maps(root)
    with (root/"nevada-latest.osm.pbf").open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == PINS["nevada-latest.osm.pbf"],
                "Unexpected nevada-latest.osm.pbf")
    pool = osmium.io.ThreadPool(1)

    def read(kind, ids):
        stream = osmium.FileProcessor(root / "nevada-latest.osm.pbf", kind, thread_pool=pool)
        return stream.with_filter(osmium.filter.IdFilter(ids))

    relations = {}
    ids = SAND | MUD | WATER | CARTS | BUNKERS | GREENS | TEES | {FESTIVAL, SINGLE, RANGE}
    for r in read(osmium.osm.RELATION, FAIRWAYS | {CLUB}):
        require(r.tags.get("type") == "multipolygon", r.id)
        if r.id == CLUB:
            require(r.tags.get("leisure") == "golf_course" and r.tags.get("access") == "private", r.id)
        else:
            require(r.tags.get("golf") == "fairway", r.id)
        require(all(m.type == "w" and m.role in ("outer", "inner") for m in r.members), r.id)
        outer = [m.ref for m in r.members if m.role == "outer"]
        holes = [m.ref for m in r.members if m.role == "inner"]
        require(len(outer) == 1, r.id)
        relations[r.id] = outer[0], holes
        ids.update(outer + holes)
    require(relations.keys() == FAIRWAYS | {CLUB} and relations[CLUB] == (134657443, [134657442]),
            "Missing ring")
    refs, tags = {}, {}
    for w in read(osmium.osm.WAY, ids):
        require(w.id in CARTS or (w.is_closed() and len(w.nodes) >= 4), w.id)
        refs[w.id] = [n.ref for n in w.nodes]
        tags[w.id] = {k:v for k,v in w.tags if k in ("golf", "natural", "landuse", "access",
                                                      "highway", "width", "bridge", "layer", "amenity")}
    require(refs.keys() == ids, "Missing way")
    for group, key, value in ((BUNKERS,"golf","bunker"), (TEES,"golf","tee"),
                              (GREENS,"golf","green"), ({SINGLE},"golf","fairway"),
                              ({RANGE},"landuse","grass"), (SAND,"natural","sand"),
                              (MUD,"natural","mud"), (WATER,"natural","water"),
                              ({FESTIVAL},"landuse","recreation_ground"), ({FESTIVAL},"amenity","festival_grounds"),
                              ({134657442},"landuse","residential"), (CARTS,"golf","cartpath"),
                              (CARTS,"access","private"), (CARTS,"highway","service")):
        require(all(tags[k].get(key) == value for k in group), (key, value))
    require(all("width" not in tags[k] for k in CARTS), "Cart path widths")
    require({k for k in CARTS if tags[k].get("bridge") == "yes"} ==
            {134124149,134124163,134124523}, "Cart bridges")
    wanted = {n for way in refs.values() for n in way}
    nodes = {n.id:project(n.location) for n in read(osmium.osm.NODE, wanted) if n.location.valid()}
    require(nodes.keys() == wanted, "Missing node")
    print(f"Input {len(nodes)} nodes, {len(refs)} ways, {len(relations)} relations", file=sys.stderr)
    return {w:[nodes[n] for n in way] for w,way in refs.items()}, relations


# A key is one native sample in the north sheet. field_pin puts world
# (x,y) at (2*x+0.5,2*y+0.5), with four taps at offsets of +/-0.25.
LEFT, TOP, COLS = -867, -1664, 4224
BAND = COLS * 1664
PLANE = BAND + 768 * 1536
SOLAR_BASE = 32 + 2880 * 2432 * 2


def taps(poly):
    points = [(2*(x-LEFT)+.5, 2*(y-TOP)+.5) for x,y in poly]
    edges = defaultdict(list)
    for (x,y),(u,v) in zip(points,points[1:]):
        for b in range(ceil(min(y,v)), ceil(max(y,v))):
            edges[b].append(ceil(x + (u-x)*(b-y)/(v-y)))
    for b, hits in edges.items():
        hits.sort()
        require(len(hits)%2 == 0, "Odd intersection count")
        for start, stop in zip(hits[::2], hits[1::2]):
            for a in range(start, stop):
                yield (b//2)*COLS + a//2, 1 << (a%2 + 2*(b%2))


def union(ways, keys):
    result = defaultdict(int)
    for key in keys:
        for k, bit in taps(ways[key]):
            result[k] |= bit
    return result


def cart_samples(ways):
    # Match lay_road's 5 m service brush, including its half-sample casing
    # and rounded ends. Preserve every native sample touching any deck.
    keep = set()
    r = 5*.323+.5
    for key in CARTS:
        path = [(2*(x-LEFT)+.5, 2*(y-TOP)+.5) for x,y in ways[key]]
        for (x,y),(u,v) in zip(path,path[1:]):
            dx, dy = u-x, v-y
            length = dx*dx+dy*dy
            if length < .0001:
                continue
            for b in range(int(min(y,v)-r), int(max(y,v)+r)+1):
                for a in range(int(min(x,u)-r), int(max(x,u)+r)+1):
                    t = min(1., max(0., ((a-x)*dx+(b-y)*dy)/length))
                    if (a-x-t*dx)**2+(b-y-t*dy)**2 <= r*r:
                        keep.add((b//2)*COLS+a//2)
    return keep


def masks(ways, relations):
    outline, holes = relations[CLUB]
    protected = set(union(ways, set(holes) | WATER | MUD | SAND | {RANGE}))
    protected.update(cart_samples(ways))
    course = {k for k,v in union(ways, [outline]).items() if v == 15 and k not in protected}
    fair = union(ways, [SINGLE])
    for relation in sorted(FAIRWAYS):
        shell, holes = relations[relation]
        cut = union(ways, holes)
        for k,bits in union(ways, [shell]).items():
            fair[k] |= bits & ~cut.get(k, 0)
    surfaces = (fair, union(ways, GREENS | TEES), union(ways, BUNKERS))
    # Two bits per sub-sample. A mapped bunker or putting surface can
    # take precedence over fairway, never over the protected ground.
    paint = defaultdict(int)
    for material, area in enumerate(surfaces, 1):
        for k, bits in area.items():
            if k in course and bits:
                for j in range(4):
                    if bits & (1 << j):
                        paint[k] = (paint[k] & ~(3 << (2*j))) | (material << (2*j))
    return dict(paint), course


def grain(x,y):
    s = (x*747796405 + y*2891336453) & 0xffffffff
    s = (((s >> (4+(s >> 28))) ^ s)*277803737) & 0xffffffff
    return (s ^ (s >> 22)) & 65535


def grade(rgb, offset):
    return sum(((6*(c+offset)-d)//5) << shift for c,d,shift in zip(rgb,(251,234,209),(16,8,0)))


def soil(k):
    y,x = divmod(k,COLS)
    def detail(u,v):
        return grain(x,y)%12 + grain(u,v)%16 + grain(u//19,v//11)%7 - 16
    def vertical(u):
        return (detail(u,2*y) + detail(u,2*y+1))//2
    return grade((210,181,158), (vertical(2*x)+vertical(2*x+1))//2)


def corrected(root, keys):
    # Only seek rows intersecting a control or geometry sample. Apply the
    # same old-value guard and exact SUN1 order as solar_clear for band 1.
    result = {}
    requested = defaultdict(list)
    for key in keys:
        y,x = divmod(key,COLS)
        requested[y].append(x)
    with (root/"north.bin").open("rb") as north, (root/"sun.bin").open("rb") as sun:
        for y, cols in requested.items():
            low, high = min(cols), max(cols)
            north.seek(32+4*(y*COLS+low))
            data = north.read(4*(high-low+1))
            sun.seek(32+2*(y//2*2880+low//2))
            bits = sun.read(2*(high//2-low//2+1))
            for x in cols:
                word, = struct.unpack_from("<I", data, 4*(x-low))
                opened = bits[2*(x//2-low//2)+1] & (1 << (x%2+2*(y%2)))
                result[y*COLS+x] = word & 0xffffff, word >> 24, bool(opened)
        sun.seek(SOLAR_BASE)
        restores = set()
        remains = (root/"sun.bin").stat().st_size-SOLAR_BASE-4
        require(remains >= 0 and remains % 12 == 0, "Invalid SUN1 repair length")
        while remains:
            size = min(12*8192, remains)
            block = sun.read(size)
            require(len(block) == size, "Truncated SUN1 repairs")
            for n,old,new in struct.iter_unpack("<III", block):
                y,x = divmod(n,5760)
                if y >= 1664 or x >= COLS:
                    continue
                k = y*COLS+x
                if k in result and result[k][0] == old:
                    result[k] = (new & 0xffffff, *result[k][1:])
                    restores.add(k)
            remains -= size
    return result, restores


def key(x, y):
    return (y-TOP)*COLS + x-LEFT


def world(k):
    return k%COLS + LEFT, k//COLS + TOP


def register(values):
    h = 14695981039346656037
    for y in range(-450, -434):
        for x in range(800, 816):
            h = ((h ^ values[key(x,y)][0])*1099511628211) & 0xffffffffffffffff
    return h


def spans(valid):
    # Six printable base-32 digits per horizontal run. No external payload.
    # 18-bit offset in a 576-wide local raster, length minus one, 4x2 bits.
    k0 = None
    for k, m in sorted(valid.items()):
        if k0 is not None:
            if k == k0+n and m == mask and n < 16 and k//COLS == k0//COLS:
                n += 1
                continue
            yield k0, n, mask
        k0, n, mask = k, 1, m
    if k0 is not None:
        yield k0, n, mask


def encode(valid):
    chunks = []
    for k, n, m in spans(valid):
        x,y = world(k)
        require(600 <= x and x+n <= 1168 and -640 <= y < -282 and 0 < m < 256, (x,y,n,m))
        code = (((y+640)*576+x-600)<<12) | ((n-1)<<8) | m
        chunks.append(''.join(chr(48+((code>>s)&31)) for s in range(25,-1,-5)))
    return ''.join(chunks)


def decode(raw):
    require(len(raw)%6 == 0, "Truncated span")
    out = {}
    for i in range(0,len(raw),6):
        bits = 0
        for c in raw[i:i+6]:
            require(48 <= ord(c) < 80, "Bad digit")
            bits = (bits<<5) | (ord(c)-48)
        pos, width, m = bits>>12, 1+((bits>>8)&15), bits&255
        x, y = pos%576+600, pos//576-640
        require(x+width <= 1168 and y < -282 and m, "Span outside course")
        for a in range(x,x+width):
            k = key(a,y)
            require(k not in out, "Duplicate sample")
            out[k] = m
    return out


START = "// Generated by tools/northgolf.py from the pinned Nevada survey."


def body(raw):
    rows = ',\n'.join('        "' + raw[i:i+192] + '"' for i in range(0,len(raw),192))
    return (START + '\n'
            'priv fn north_golf_data(mut day:[u32],sun:[u8],cover:[u8]) {\n'
            '    for row in [\n' + rows + '\n'
            '    ] {north_golf_runs(mut day,sun,cover,row)}\n'
            '}\n')


def reference(k, mask, sample):
    # Independent channel arithmetic matching cartography and valley_paint.
    # Compare the original daylight colour at this position before substituting any taps.
    prior, cover, opened = sample
    if cover or not opened:
        return prior
    y,x = divmod(k,COLS)

    def tint(rgb, bias):
        return tuple(max(0,min(255,v+bias)) for v in rgb)

    def tap(j, material):
        u,v = 2*x+j%2, 2*y+j//2
        seed = grain(u,v)
        if not material:
            return tint((210,181,158), grain(x,y)%12 + seed%16 + grain(u//19,v//11)%7 - 16)
        wide = grain(u//17,v//13)%23 - 11
        half = int((grain(u//5,v//4)%25 - 12)/2)
        if material == 1:
            base = tint((100,140,68),wide+((u+2*v)%24)//12*9)
        elif material == 2:
            base = tint((142,173,88),half)
        else:
            base = tint((240,211,161),wide+half)
        return tint(base,seed%17-8)

    def filtered(code):
        taps = [tap(j,(code>>(2*j))&3) for j in range(4)]
        channels = [((a+c)//2+(b+d)//2)//2 for a,b,c,d in zip(*taps)]
        colors = [max(low,min(255,(v*6-bias)//5)) for v,bias,low in
                  zip(channels,(251,234,209),(6,6,12))]
        return int.from_bytes(bytes(colors),'big')

    return filtered(mask) if prior == filtered(0) else prior


def feature_counts(ways, relations, valid):
    for label, ids, code in (("fairways", FAIRWAYS | {SINGLE}, 1), ("greens", GREENS, 2),
                             ("tees", TEES, 2), ("bunkers", BUNKERS, 3)):
        missing = []
        for i in sorted(ids):
            outer, holes = relations.get(i,(i,[]))
            cut = union(ways, holes)
            if not any(not (bit & cut.get(k,0)) and ((valid.get(k,0) >> (2*(bit.bit_length()-1)))&3) == code
                       for k,bit in taps(ways[outer])):
                missing.append(i)
        skipped = [1322433948,1322636699,1322636701,1322636702] if label == "tees" else []
        require(missing == skipped, ("Feature coverage",label,missing))
        print(label, len(ids)-len(missing), "of", len(ids), "skipped", missing, file=sys.stderr)


def verify_taps(ways, relations, decoded):
    # Check the scan conversion independently. Cast rays in world space at
    # each quarter offset, without translating or rounding any polygon vertex.
    def inside(x,y,i):
        outline, holes = relations.get(i, (i,[]))

        def ring(way):
            odd = False
            points = ways[way]
            for (l,t),(r,b) in zip(points,points[1:]):
                if (t>y) != (b>y) and x < l+(r-l)*(y-t)/(b-t):
                    odd = not odd
            return odd

        return ring(outline) and not any(map(ring,holes))

    boxes = {}
    for i in FAIRWAYS | {SINGLE} | GREENS | TEES | BUNKERS:
        xs,ys = zip(*ways[relations.get(i,(i,None))[0]])
        material = 3 if i in BUNKERS else 2 if i in GREENS or i in TEES else 1
        boxes[i] = min(xs),min(ys),max(xs),max(ys),material
    for k,m in decoded.items():
        a,b = world(k)
        candidates = [(i,c) for i,(l,t,r,d,c) in boxes.items()
                      if l<=a+.25 and r>=a-.25 and t<=b+.25 and d>=b-.25]
        for j in range(4):
            x,y = a-.25+.5*(j%2), b-.25+.5*(j//2)
            require(inside(x,y,CLUB), ("Outside course",x,y))
            hit = max((c for i,c in candidates if inside(x,y,i)), default=0)
            require(hit == ((m>>(2*j))&3), ("Wrong material",x,y))
    print("Independent point-in-polygon checks",4*len(decoded),file=sys.stderr)


def check(root):
    ways, relations = source(root)
    paint, course = masks(ways, relations)
    festival = union(ways,[FESTIVAL])
    reg = {key(x,y) for y in range(-450,-434) for x in range(800,816)}
    values, restored = corrected(root, course | festival.keys() | reg)
    require(register(values) == 0x70c4229795b80257, "Post-solar registration")
    require(len(reg & restored) == 6, "Expected six solar corrections in the control")
    valid = {k:m for k,m in paint.items() if values[k] == (soil(k),0,True)}
    raw = encode(valid)
    decoded = decode(raw)
    require(decoded == valid and len(decoded) == 14621, "Span round trip")
    verify_taps(ways,relations,decoded)
    require(len(valid.keys() & restored) == 154, "Solar count")
    require(valid.keys().isdisjoint(festival), "Festival Grounds")
    require(valid.keys().isdisjoint(cart_samples(ways)), "Cart paths and bridges")
    require(valid.keys().isdisjoint(union(ways, {134657442, RANGE} | SAND | WATER | MUD)),
            "Inner residential island, range, sand, mud or water")
    counts = Counter((m >> (2*j)) & 3 for m in valid.values() for j in range(4))
    require([counts[i] for i in range(4)] == [6168,43927,5337,3052], "Material counts")
    updated = {}
    for k,m in paint.items():
        rgb,cover,opened = values[k]
        result = reference(k,m,values[k])
        require((result != rgb) == (k in decoded), ("Material check",world(k)))
        if k in decoded:
            require(reference(k,m,(rgb ^ 1,0,True)) == (rgb ^ 1), "Changed source")
            require(reference(k,m,(rgb,1,True)) == rgb, "Covered")
            require(reference(k,m,(rgb,0,False)) == rgb, "No sun receiver")
            require(reference(k,m,(result,0,True)) == result, "Second pass")
            updated[k] = result
    for i in (134657443,134657442,FESTIVAL):
        xs,ys = zip(*ways[i])
        print(i,len(xs),"refs",tuple(round(v,3) for v in (min(xs),min(ys),max(xs),max(ys))), file=sys.stderr)
    feature_counts(ways,relations,valid)
    def exact(k):
        return values[k] == (soil(k),0,True)
    lawn = {grade((121,145,67),n) for n in range(-37,38)}
    festival_bare = sum(map(exact,festival))
    festival_lawn = sum(values[k][0] in lawn for k in festival)
    require((len(festival),festival_bare,festival_lawn) == (15858,1,7877), "Festival control")
    print("Festival",len(festival),"samples,",festival_bare,"bare,",
          festival_lawn,"lawn palette",file=sys.stderr)
    print("Outside explicit play", len(course)-len(paint), "samples,",
          sum(map(exact,course-paint.keys())), "bare", file=sys.stderr)
    print("Mapped",len(paint),"samples,",sum(bool(values[k][1]) or not values[k][2] for k in paint),
          "closed or covered,",len(valid),"changes in",len(raw)//6,"spans",file=sys.stderr)
    print("Taps (keep, fairway, green/tee, bunker)",[counts[i] for i in range(4)],file=sys.stderr)
    for label, group in (("fairway",valid),("green",union(ways,GREENS)),("tee",union(ways,TEES)),
                         ("bunker",valid),("edge",valid),("solar",restored)):
        target = {"fairway":85,"green":170,"tee":170,"bunker":255,"edge":1,"solar":85}[label]
        k = min((k for k in group if valid.get(k)==target),
                key=lambda k:(abs(world(k)[0]-900)+abs(world(k)[1]+435), k))
        x,y = world(k)
        print(f"{label}  ({x},{y})  ({2*x+228},{2*y+1289})  {target:02x}  "
              f"{values[k][0]:06x} -> {updated[k]:06x}", file=sys.stderr)
    # Check the scalar Blood regression vectors and the saved daylight
    # evidence for a former fixed shadow independently of the span encoding.
    for x,y,m,before,after in (
        (900,-435,0x55,0xc8a992,0x3b6e1d), (893,-497,0xaa,0xcbab95,0x84ac4b),
        (900,-391,0xaa,0xc9aa93,0x79a241), (905,-436,0xff,0xccac96,0xf0d099),
        (903,-432,0x01,0xccac96,0xaaa07a), (1031,-409,0x55,0xbf9f89,0x4d802f)):
        k = key(x,y)
        require((decoded[k],values[k][0],updated[k]) == (m,before,after), ("Witness",x,y))
    with (root/"north.bin").open("rb") as f:
        k = key(1031,-409)
        f.seek(32+4*k)
        require(k in restored and struct.unpack("<I",f.read(4))[0] == 0x50423f, "Shadow control")
    return body(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--emit", action="store_true", help="print the generated function to stdout")
    group.add_argument("--check", action="store_true", help="verify the checked-in Blood data (default)")
    args = parser.parse_args()
    result = check(args.survey)
    if args.emit:
        sys.stdout.write(result)
    else:
        path = Path(__file__).resolve().parents[1]/"src"/"northgolf.blood"
        text = path.read_text()
        require(text.count(START) == 1 and text.endswith(result), "Stale generated helper")
        print("Verified northgolf.blood ground data")
    # The launcher's high-water mark can survive exec in getrusage. Linux
    # reports the current process image's own virtual and resident peaks here.
    status = Path("/proc/self/status")
    if status.is_file():
        for line in status.read_text().splitlines():
            if line.startswith(("VmPeak:", "VmHWM:")):
                print(line, file=sys.stderr)


if __name__ == "__main__":
    main()
