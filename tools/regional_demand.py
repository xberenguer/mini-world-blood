"""Read-only 2025 demand templates. No geometry, clock or dispatch side effects."""
import gzip
import json

def _round(total,den):
    return (2*total+den)//(2*den)

def _quota(series,den,carry=0):
    result=[]
    for v in series:
        result.append(_round(carry+v,den)-_round(carry,den))
        carry+=v
    return tuple(result)

def _lane_values(source,heading,raw_lane):
    rows=source['directions'][heading]
    if raw_lane is None:
        return [sum(col) for col in zip(*rows)]
    if type(raw_lane)!=int or not 1<=raw_lane<=len(rows):
        raise ValueError('TMAS lanes are 1-based from travel right')
    return rows[raw_lane-1]

def outer_lane(left_index,through_lanes):
    """Sloan only, with all three through lanes verified in left-to-right offset order."""
    if through_lanes!=3 or type(left_index)!=int or not 0<=left_index<3:
        raise ValueError('expected three aligned Sloan through lanes')
    return 3-left_index

class Demand:
    """Index a station first. A way may belong to multiple independent counter cuts."""
    def __init__(self,path):
        with gzip.open(path,'rt',encoding='utf8') as f:
            obj=json.load(f)
        if obj.get('schema')!='regional-demand-1':raise ValueError('unexpected demand file')
        self.stations=obj['stations']
        self.sources=obj['sources']
        self.provenance=obj['provenance']

    def _lookup(self,station,way,sign):
        if type(sign)!=int or sign not in (-1,1) or type(way)!=int:raise ValueError('expected integer way and sign')
        meta=self.stations[station]
        if meta['basis']=='hold':raise ValueError(meta['reason'])
        for edge in meta['anchors']:
            if edge['way']==way and edge['sign']==sign:
                return meta,self.sources[meta['source']],edge['heading']
        raise KeyError((station,way,sign))

    def weights(self,station,way,sign,*,lane=None):
        """168 fractions of a whole station week. Sum across directions once."""
        meta,s,h=self._lookup(station,way,sign)
        if lane is not None and meta['basis']!='sloan_lane_means':raise ValueError('no observed lane allocation')
        v=_lane_values(s,h,lane)
        return tuple(x/s['week'] for x in v)

    def day(self,station,way,sign,weekday,*,lane=None,counts=False):
        """One local civil-day template, Sunday=0. 24 vph means or integer admissions."""
        if type(weekday)!=int or not 0<=weekday<7:raise ValueError('weekday must be 0..6')
        meta,s,h=self._lookup(station,way,sign)
        j=weekday*24
        if meta['basis']=='sloan_lane_means':
            rows=s['directions'][h]
            den=s['denominator']
            if lane is not None:rows=[_lane_values(s,h,lane)]
            if counts:
                # Match the Sloan baseline exactly, rounding each lane-day independently.
                return tuple(map(sum,zip(*(_quota(v[j:j+24],den) for v in rows))))
            return tuple(sum(v[k] for v in rows)/den for k in range(j,j+24))
        if lane is not None:raise ValueError('analogue has no transferable lane counts')
        v=_lane_values(s,h,None)
        den=s['week']
        scale=7*meta['aadt']
        if not counts:return tuple(x*scale/den for x in v[j:j+24])
        # Carry the station remainder through both directions and all days.
        prior=sum(v[:j])+sum(sum(row) for d,rows in s['directions'].items() if d<h for row in rows)
        if meta['basis']=='short_week_simulation':prior=0  # Existing short survey repeats the same rounded day.
        return _quota((x*scale for x in v[j:j+24]),den,prior*scale)
