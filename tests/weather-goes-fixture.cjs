'use strict';
// Small, entirely synthetic HDF5 objects. No NOAA payload or network.
const assert = require('node:assert/strict');
const {deflateSync} = require('node:zlib');

const bytes = (...xs) => Buffer.from(xs);
const cat = (...items) => Buffer.concat(items);
const text = s => Buffer.from(s,'ascii');
const hex = s => Buffer.from(s,'hex');
function le(n,width=8) {
  const b = Buffer.alloc(width);
  b.writeUIntLE(n,0,Math.min(6,width));
  return b;
}

// HDF5 metadata checksum, computed independently with three wrapping lanes.
function checksum(b) {
  const x = new Uint32Array(3).fill(0xdeadbeef+b.length);
  const rotate = (n,r) => (n << r) | (n >>> (32-r));
  for (let p=0; p<b.length; p+=12) {
    for (let i=0; i<12 && p+i<b.length; i++) x[i>>2] += b[p+i] << (8*(i%4));
    if (p+12 >= b.length) {
      [14,11,25,16,4,14,24].forEach((r,i) => {
        const a=(i+2)%3, c=(i+1)%3;
        x[a]=(x[a]^x[c])-rotate(x[c],r);
      });
    } else {
      [4,6,8,16,19,4].forEach((r,i) => {
        const a=i%3, c=(i+2)%3;
        x[a]=(x[a]-x[c])^rotate(x[c],r);
        x[c]+=x[(i+1)%3];
      });
    }
  }
  return le(x[2],4);
}
const seal = b => cat(b,checksum(b));
const message = (id,body) => cat(bytes(id),le(body.length,2),bytes(0,0,0),body);
const shape = (...counts) => cat(bytes(2,counts.length,1,1),...counts.concat(counts).map(n=>le(n)));
const byteType = hex('100000000100000000000800');
const compact = message(21,cat(bytes(0,3,0,0),Buffer.alloc(24,255)));
function attribute(key,x) {
  let type,space,value;
  if (typeof x === 'string') {
    type=cat(le(19,4),le(x.length,4)); space=bytes(2,0,0,0); value=text(x);
  } else if (Array.isArray(x)) {
    type=byteType; space=shape(x.length); value=Buffer.from(x);
  } else {
    const narrow=['scale_factor','add_offset'].includes(key);
    type=hex(narrow?'11201f000400000000002000170800177f000000':'11203f000800000000004000340b0034ff030000');
    value=Buffer.alloc(narrow?4:8);
    if (narrow) value.writeFloatLE(x); else value.writeDoubleLE(x);
    space=shape(1);
  }
  return message(12,cat(bytes(3,0),le(key.length+1,2),le(type.length,2),
    le(space.length,2),bytes(0),text(key),bytes(0),type,space,value));
}

function fixture({legacy=false,damage='',index,whole=false}) {
  const key='ABI-L2-ACMC/2024/036/21/OR_ABI-L2-ACMC-M6_G18_s20240362151170_e20240362153543_c20240362154459.nc';
  const source={key, size:damage==='budget'?500000:240000, arrival:1707170108, observed:1707170034};
  const raw=Buffer.alloc(source.size);
  let cursor=legacy?170000:22000, data=legacy?24000:145000;
  function store(b) {const p=cursor; cursor+=b.length; b.copy(raw,p); return p;}
  function object(fields,attrs) {
    const body=cat(...fields,compact,...Object.entries(attrs).map(([k,v])=>attribute(k,v)));
    return seal(cat(text('OHDR'),bytes(2,legacy?45:13),Buffer.alloc(legacy?16:0),le(body.length,2),body));
  }
  const projection=store(object([],{
    grid_mapping_name:'geostationary',sweep_angle_axis:'x',
    longitude_of_projection_origin:damage==='longitude'?-137.3:-137,
    latitude_of_projection_origin:0,perspective_point_height:35786023,
    semi_major_axis:6378137,semi_minor_axis:6356752.31414,inverse_flattening:298.2572221
  }));
  function axis(x,n) {
    const b=Buffer.alloc(2*n);
    for (let i=0; i<n; i++) b.writeUInt16LE(i+(damage==='axis' && i===41?1:0),i*2);
    return store(object([message(1,shape(n)),message(3,hex('100800000200000000001000')),
      message(8,cat(bytes(3,1),le(store(b)),le(b.length)))],
      {axis:x?'X':'Y',units:'rad',scale_factor:x?0.000056:-0.000056,add_offset:x?-0.069972:0.128212}));
  }
  const cellY=491+Math.floor(index/205), cellX=2005+index%205;
  function plane(mask) {
    const tree=Buffer.alloc(24+60*40);
    tree.write('TREE'); tree[4]=1; tree[6]=60; tree.fill(255,8,24);
    for (let i=0; i<60; i++) {
      const p=24+40*i,row=250*Math.floor(i/10),col=250*(i%10);
      tree.writeUInt32LE(row,p+8);tree.writeUInt32LE(col,p+16);
      tree.writeUInt32LE(1,p);tree.writeUInt32LE(100000+i,p+32);
      if (!whole && i!==18 && i!==28) continue;
      const tile=Buffer.alloc(damage==='inflate'?70000:62500,mask && damage!=='clear'?3:0);
      for (let y=-1;y<=1;y++) for(let x=-1;x<=1;x++) {
        const a=cellY+y-row, b=cellX+x-col;
        if (a<0 || a>=250 || b<0 || b>=250) continue;
        if (!x && !y) tile[a*250+b]=mask?(damage==='missing'?255:1):(damage==='quality'?6:0);
        if (x===1 && y===1 && !mask) tile[a*250+b]=255;
      }
      const compressed=deflateSync(tile,{level:damage==='budget'?0:6});
      if (damage==='stream') compressed[compressed.length-1]^=2;
      tree.writeUInt32LE(compressed.length,p);
      tree.writeUInt32LE(damage==='offset'?source.size-4:data,p+32);
      if (damage==='filter') tree[p+4]=1;
      if (damage==='coordinate') tree[p+8]^=1;
      compressed.copy(raw,data); data+=compressed.length;
      if (damage==='scattered') data++; // no contiguous range to coalesce
    }
    const pipeline=hex(legacy?'020101000100010001000000':'02020200010001000100000001000100010004000000');
    const attrs={_FillValue:[255],grid_mapping:'goes_imager_projection',
      ...(mask?{coordinates:'y x',flag_values:[0,1,2,3],flag_meanings:'clear probably_clear probably_cloudy cloudy'}:
        {units:'1',flag_values:[0,1,2,3,4,5,6],flag_meanings:'good_quality_qf bad_quality_qf space_qf spare spare spare degraded_quality_qf'})};
    if (damage==='class') attrs.flag_values=[0,1,3,2];
    return store(object([message(1,shape(1500,2500)),message(3,byteType),
      message(5,hex('032b01000000ff')),message(11,pipeline),
      message(8,cat(bytes(3,2,3),le(store(tree)),le(250,4),le(250,4),le(1,4)))],attrs));
  }
  const links={goes_imager_projection:projection,x:axis(true,2500),y:axis(false,1500),ACM:plane(true),DQF:plane(false)};
  const heapAt=cursor, direct=cursor+146;
  const block=Buffer.alloc(512);block.write('FHDB');block.writeUInt32LE(heapAt,5);
  let written=21;
  const rows=Object.entries(links).map(([name,at])=>{
    const l=cat(bytes(1,4),le(0),bytes(name.length),text(name),le(at));
    const row=cat(checksum(text(name)),bytes(0),le(written,4),le(l.length,2));
    l.copy(block,written);written+=l.length;return row;
  });
  checksum(block).copy(block,17);
  const heap=Buffer.alloc(142); heap.write('FRHP'); heap[5]=7;heap[9]=2;
  heap[70]=rows.length;heap[110]=4;heap.writeUInt32LE(512,112);
  heap.writeUInt32LE(65536,120);heap[128]=32;heap[130]=1;heap.writeUInt32LE(direct,132);
  store(seal(heap));store(block);
  const leaf=store(seal(cat(text('BTLF'),bytes(0,5),...rows)));
  const head=store(seal(cat(text('BTHD'),bytes(0,5),le(512,4),le(11,2),bytes(0,0,100,40),
    le(leaf),le(rows.length,2),le(rows.length))));
  const info=message(2,cat(bytes(0,3),le(0),le(heapAt),le(head),Buffer.alloc(8,255)));
  const root=object([info],{dataset_name:key.split('/').pop(),platform_ID:damage==='satellite'?'G17':'G18',scene_id:'CONUS',
    time_coverage_start:'2024-02-05T21:51:17.0Z',time_coverage_end:damage==='time'?'2024-02-05T21:53:54.4Z':'2024-02-05T21:53:54.3Z'});
  root.copy(raw,48);
  seal(cat(hex('894844460d0a1a0a02080800'),le(0),Buffer.alloc(8,255),le(raw.length),le(48))).copy(raw);
  if (damage==='checksum') raw[direct+24]^=1;
  assert(cursor<raw.length && data<raw.length);
  return {raw,source};
}
module.exports = fixture;
