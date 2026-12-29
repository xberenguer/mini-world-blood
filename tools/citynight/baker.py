"""Assemble the private neutral baker in scratch. The reference stays read-only."""
from pathlib import Path
import argparse
import re

HERE = Path(__file__).resolve().parent
DECL = re.compile(r'^(?:@[^\n]*\n)*(?:(?:priv|pub) )?(?:fn |struct |enum |type |const |test )([\w"]+)', re.M)


def declarations(source, table):
    hits = list(DECL.finditer(source))
    for m, end in zip(hits, [v.start() for v in hits[1:]] + [len(source)]):
        if '"' not in m[1]:
            text = source[m.start():end]
            table[m[1]] = re.sub(r'^\s*//[^\n]*', '', text, flags=re.M).strip() + '\n'


def reachable(table, roots):
    # Keep the offline driver independent of the desktop and native host.
    pending = set(roots)
    seen = set()
    while pending:
        key = pending.pop()
        seen.add(key)
        source = re.sub(r'"[^"\n]*"|//[^\n]*', ' ', table[key])
        names = re.findall(r'(?<!\.)\b(?:[A-Z]\w*|[a-z_]\w*(?=\s*\())', source)
        pending.update(name for name in names if name in table and name not in seen)
    return 'namespace projector\n\n' + '\n'.join(table[k] for k in sorted(seen))


def read_sources(src):
    table = {}
    for f in sorted(src.glob('*.blood')):
        if 'test' not in f.name:
            declarations(f.read_text(), table)
    return table


def assemble(neutral, dest):
    # Use the old cap producer, after exactly the two neutral brush omissions.
    table = read_sources(neutral/'source'/'src')
    if 'ground_tone(f.ground[left],195)' in table['landscaping'] or \
            'ground_tone(f.ground[below],185)' in table['map_parking'] or \
            'i15_level(band,route,x,y-d)' not in table['i15_facet']:
        raise ValueError('wrong neutral source edition')
    for name in ('roads', 'poles', 'emit'):
        declarations((HERE/(name+'.blood.in')).read_text(), table)

    def sub(key, old, new):
        if table[key].count(old) != 1:
            raise ValueError(f'unrecognized declaration {key}: {old}')
        table[key] = table[key].replace(old, new)

    sub('MapField', 'struct MapField {', 'struct MapField {\n    city:Vec<u8>=Vec.filled(0,0u8)')
    sub('Survey', 'struct Survey {', 'struct Survey {\n    poles:Vec<u8>=Vec.filled(0,0u8)')
    sub('read_survey', '"nevada-latest.osm.pbf"', '"NEUTRAL/nevada-latest.osm.pbf"')
    sub('read_survey', '    if !map_decode', '''    if !nevada_district_input(raw.view_of()) {return false}
    if std.os.args()[1]!="control" {
        let poles=try {std.sys.Fs.read_regular_bounded_nofollow(std.os.args()[1],CITY_POLE_FILE)?}
            catch {std.sys.IoError{..}=>return false}
        if !city_poles_valid(poles.view_of()) {return false}
        data.poles=std.bytes.Bytes.into_vec(move poles)
    }
    if !map_decode''')
    sub('lay_road', 'let pavement=f.terminal && !casing && (', 'let road=(')
    sub('lay_road', '    let b=road_brush(w)', '    let pavement=f.terminal && !casing && road\n    let b=road_brush(w)')
    sub('lay_road', '                if unlit {vgt_mask', '''                if f.city.len()>0 {city_mark(mut f,x,y,road && !w.aisle)}
                if unlit {vgt_mask''')
    sub('roadside', 'if w.kind==.Road || side==1 {', 'if f.city.len()==0 && (w.kind==.Road || side==1) {')
    sub('north_streets', '    streetscape(mut rim,nearby)', '''    if field.city.len()>0 {city_paving(mut rim)}
    streetscape(mut rim,nearby)''')
    for key, origin, quiet in [('bake_south', 'MAP_LEFT,0', 'quiet'), ('nc_band', 'NORTH_LEFT,top', '[]'),
                               ('valley_band', 'left,top', '[]'), ('bake_west_rows', 'left,top-128', 'field.vgt_quiet')]:
        sub(key, '    draw_blocks(mut field,', '''    if data.poles.len()>0 {city_paving(mut field)}
    draw_blocks(mut field,''')
        sub(key, '    let daylight=map_project',
            f'    let streets=city_road_mask(mut field,data.poles,{origin},{quiet})\n    let daylight=map_project')
        call = 'map_night(light,mut dark,' if key == 'bake_south' else f'survey_night(light,mut dark,cols,rows,{origin},'
        sub(key, call+quiet+')', call+'streets)')
    table['road_tests'] = (HERE/'roadtests.blood.in').read_text().split('namespace projector')[1]
    # Constants following a range delimiter or inside interpolation do not
    # appear in the call graph. Keep the neutral producer's exact imports.
    source = reachable(table, ['main', 'road_tests', 'NORTH_ROADS', 'apm_clear',
                               'NEVADA_SUPPLEMENT_CREDIT', 'POINT_H', 'POINT_W'])
    source = source.replace("needs {std.sys.Fs", "needs {std.sys.Env,std.sys.Fs")
    if any(c in str(neutral) for c in '"$\\\r\n'):
        raise ValueError('unsupported path')
    (dest/'src').mkdir(parents=True, exist_ok=False)
    (dest/'package.blood').write_text('Package {\n    name: "projector"\n    entry: "projector.main"\n}\n')
    (dest/'src'/'emit.blood').write_text(source.replace('NEUTRAL/', str(neutral)+'/'))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('neutral', type=Path)
    p.add_argument('scratch', type=Path)
    a = p.parse_args()
    assemble(a.neutral.resolve(), a.scratch)
