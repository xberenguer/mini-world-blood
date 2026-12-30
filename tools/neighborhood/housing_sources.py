"""Rebuild the two pinned Nevada reviews from local Census GeoJSON responses."""
from argparse import ArgumentParser
from contextlib import ExitStack
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from . import housing as h, housing_november as n
from .frontage import Polygon, project

BLOCKS = 'e16d93cb0120dfc730d1d96fc700f3fd1f622e0ac8ecde47cb107d377b5844f8'
SEED = 'e6123595a8ba78b8e8103d5fc48c52a568a1d06b9db20d0708213a1f78391e03'
EXTRA = '8b3fb95156321ada640bb9ffd1de7f63779f4edaddf7dbcaebfa914be8a3fe90'
# CSV and July FeatureCollection. The initial release rounded its distance field.
PINS = {
    'initial': ('f51217a8d1063baa069a11c11287d78448c02116e8b434d6c9815e6a06fd83c7',
                '9466a414432ff66cdc900bb1ca1c49b4a7753393c9fff47bbecbffa8d5994001'),
    'expanded': ('249e3198a83d09a7eeee81b783e945219ea3524fa9648719f01f05ee8c4ef15e',
                 '4aa5c3d47bba1f9109c52f88c733872ef836f17cb8a61964b8a1198e28c55f81'),
}
FIELDS = {
    'initial': 'geoid crossing_sample july_gain_sample hu20 hu23jul hu24jul hu25jul hu26jul '
               'hu26nov nov_minus_20 nov_minus_jul gq20 gq26jul gq26nov int20_lat int20_lon '
               'int20_strip_x int20_strip_y int20_inside_jul boundary_check_m area_delta_pct '
               'west south east north',
    'expanded': 'geoid priority hu20 hu23jul hu24jul hu25jul hu26jul hu26nov gq20 '
                'gq26jul gq26nov boundary_check_m int20_inside_jul',
}


def archive(folder, pin):
    """Pin raw bytes and names before parsing. Ignore separate receipt metadata."""
    files = sorted(folder.glob('*.geojson'))
    manifest = ''.join(f'{h.digest(f)}  {f.name}\n' for f in files)
    if sha256(manifest.encode()).hexdigest() != pin:
        raise ValueError(f'{folder.name}: unexpected or incomplete Census archive')
    return {f.name:f for f in files}


def features(path):
    obj = json.loads(path.read_bytes())
    if obj.get('type') != 'FeatureCollection' or obj.get('exceededTransferLimit'):
        raise ValueError('incomplete response')
    items = obj['features']
    result = {f['properties']['GEOID']:f for f in items}
    if not items or len(result) != len(items):
        raise ValueError('empty or repeated block')
    return result


def merge(pairs, july, original, group):
    if july.keys() != original.keys():
        raise ValueError('unpaired Census features')
    for key, feature in july.items():
        if key in pairs:
            a,b,groups = pairs[key]
            if a != feature or b != original[key] or groups != ['crossing'] or group != 'gain':
                raise ValueError('conflicting or repeated block')
            groups.append(group)
        else:
            pairs[key] = feature,original[key],[group]


def sources(folder, edition):
    seed = archive(folder/'seed',SEED)
    pairs = {}
    for group,july,original in (('crossing','crossing','crossing-tiger20'),('gain','south','tiger20')):
        merge(pairs,features(seed[f'growth-{july}.geojson']),
              features(seed[f'growth-{original}.geojson']),group)
    if edition == 'expanded':
        extra = archive(folder/'receipts',EXTRA)
        for name in sorted(extra):
            if name.endswith('-july.geojson'):
                merge(pairs,features(extra[name]),features(extra[name.replace('-july','-original')]),
                      name.split('-')[0])
    return pairs


def point(lon, lat):
    return complex((lon+115.1728)*90000,(lat-36.1142)*111000)


def rings(feature):
    shape = feature['geometry']
    parts = shape['coordinates']
    if shape['type'] == 'Polygon':
        parts = [parts]
    lines = [[point(*p) for p in r] for part in parts for r in part]
    if (shape['type'] not in ('Polygon','MultiPolygon') or not lines
            or any(len(r)<4 or r[0]!=r[-1] for r in lines)):
        raise ValueError('invalid Census polygon')
    return lines


def directed(first, second):
    """Greatest vertex distance to the opposite boundary, including holes."""
    edges = [(a,b-a) for r in second for a,b in zip(r,r[1:]) if a!=b]
    worst = 0.
    for ring in first:
        for p in ring[:-1]:
            best = float('inf')
            for a,d in edges:
                t = ((p-a)/d).real
                q = a if t<=0 else a+d if t>=1 else a+t*d
                best = min(best,abs(p-q))
                if best <= worst:
                    break
            worst = max(worst,best)
    return worst


def area(lines):
    return abs(sum((a.conjugate()*b).imag for r in lines for a,b in zip(r,r[1:])))/2


def record(key, pair, baseline, value, edition):
    july,original,groups = pair
    old,new = rings(original),rings(july)
    a,b = original['properties'],july['properties']
    if baseline != a['HU100'] or baseline != b['TOT_HUTAB20']:
        raise ValueError('baseline count mismatch')
    lat,lon = float(a['INTPTLAT']),float(a['INTPTLON'])
    p = point(lon,lat)
    inside = int(Polygon(new,key).contains(p.real,p.imag))
    dist = max(directed(old,new),directed(new,old))
    counts = (baseline,*(b[f'TOT_HUACS{i}'] for i in range(23,27)),value.units)
    gq = b['TOT_GQTAB20'],b['TOT_GQACS26'],value.quarters
    if edition == 'expanded':
        group = 'seed' if groups[0] in ('crossing','gain') else groups[0]
        return (key,group,*counts,*gq,dist,inside),july
    crossing,gain = int('crossing' in groups),int('gain' in groups)
    props = dict(b,hu26nov=value.units,gq26nov=value.quarters,crossing_sample=crossing,
                 july_gain_sample=gain)
    x,y = project(p)
    coords = july['geometry']['coordinates']
    parts = [coords] if july['geometry']['type']=='Polygon' else coords
    xs,ys = zip(*(pt for part in parts for r in part for pt in r))
    row = (key,crossing,gain,*counts,value.units-baseline,value.units-b['TOT_HUACS26'],*gq,
           lat,lon,round(x,3),round(y,3),inside,round(dist,2),round(100*(area(new)/area(old)-1),3),
           min(xs),min(ys),max(xs),max(ys))
    return row,dict(july,properties=props)


def prepare(archive_dir, edition, blocks, counts, review, boundaries):
    if h.digest(blocks)!=BLOCKS or h.digest(counts)!=n.COUNT_SHA256:
        raise ValueError('unexpected Nevada source edition')
    pairs = sources(archive_dir,edition)
    roots = n.original(blocks)
    with counts.open(encoding='utf-8-sig',newline='') as f:
        records,splits,_ = n.read_counts(f)
    if pairs.keys() & splits or not pairs.keys() <= records.keys():
        raise ValueError('split or missing November block')
    with ExitStack() as stack:
        csv_path,geo_path = [Path(stack.enter_context(TemporaryDirectory(dir=p.parent)))/'staged'
                             for p in (review,boundaries)]
        shapes = []
        with csv_path.open('x',encoding='ascii',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(FIELDS[edition].split())
            for key in sorted(pairs):
                row,feature = record(key,pairs[key],roots[key],records[key],edition)
                writer.writerow(row)
                shapes.append(feature)
        with geo_path.open('x',encoding='ascii',newline='') as f:
            json.dump(dict(type='FeatureCollection',features=shapes),f,separators=(',',':'))
            f.write('\n')
        if (h.digest(csv_path),h.digest(geo_path)) != PINS[edition]:
            raise ValueError('review differs from pinned edition')
        n.publish([(csv_path,review),(geo_path,boundaries)])


if __name__ == '__main__':
    os.umask(0o077)
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--edition',required=True,choices=PINS)
    for option in ('archive','blocks','november-counts','review','boundaries'):
        parser.add_argument('--'+option,type=Path,required=True)
    args = parser.parse_args()
    try:
        prepare(args.archive,args.edition,args.blocks,args.november_counts,args.review,args.boundaries)
    except (OSError,ValueError) as exc:
        parser.error(str(exc))
