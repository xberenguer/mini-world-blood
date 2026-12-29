'use strict';
// Only the top and bottom scanlines of the 512 by 238 grid are clipped.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const source = fs.readFileSync(path.join(__dirname,'../src/font.blood'),'utf8');
const font = [...source.matchAll(/^\s*(\d+) => (\d+),/gm)].map(match => +match[2]);
assert.equal(font.length,95);
const shapes = [[5,30],[0,35],[0,30]].map(([skip,length]) => {
  const masks = new Set();
  const count = 2**length;
  for (const glyph of font) {
    const mask = Math.floor(glyph/2**skip)%count;
    masks.add(mask);
    masks.add(count-1-mask);
  }
  return masks;
});

module.exports = function checkAscii(rgba) {
  assert.equal(rgba.byteLength,2560*1664*4);
  const pixels = new Uint32Array(rgba.buffer,rgba.byteOffset,2560*1664);
  let ink = 0;
  for (let row=0;row<238;row++) {
    const set = row === 0 ? shapes[0] : row === 237 ? shapes[2] : shapes[1];
    const height = row === 0 || row === 237 ? 6 : 7;
    const start = Math.max(0,row*7-1)*2560;
    for (let column=0;column<512;column++) {
      const at = start+5*column;
      const paper = pixels[at];
      let pen = paper, bits = 0, bit = 1;
      for (let j=0;j<height;j++) {
        for (let i=0;i<5;i++,bit*=2) {
          const color = pixels[at+j*2560+i];
          if (paper === color) continue;
          if (pen !== paper && pen !== color) throw Error('Extra color at '+column+','+row);
          pen = color;
          bits += bit;
        }
      }
      if (!set.has(bits)) throw Error('Unknown printable glyph at '+column+','+row);
      if (bits) ink++;
    }
  }
  return ink;
};
