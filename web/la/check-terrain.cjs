'use strict';
// Compare the final 5 x 7 ASCII grid to native --la-view captures made
// with and without the optional ground ZIP. Keep all paths outside Git.
const {chromium} = require('playwright');
const {pathToFileURL} = require('node:url');
const {statSync,readFileSync} = require('node:fs');
const {join,resolve} = require('node:path');
const assert = require('node:assert/strict');
const [page,zip,before,after] = process.argv.slice(2);
const url = pathToFileURL(resolve(page)).href;
assert.equal(statSync(zip).size,766526506);
const hashes = dir => Object.fromEntries(readFileSync(join(dir,'shots.sha'),'utf8')
  .trim().split('\n').map(line=>line.trim().split(/\s+/).reverse()));
const plain = hashes(before), fine = hashes(after);
const views = readFileSync(join(after,'locations'),'utf8').trim().split('\n')
  .map(row=>row.trim().split(/\s+/).slice(0,5));
const digest = page => page.evaluate(async () => {
  const canvas = document.querySelector('canvas');
  const rgba = canvas.getContext('2d').getImageData(0,0,2560,1664).data;
  const header = new TextEncoder().encode('P6\n2560 1664\n255\n');
  const ppm = new Uint8Array(header.length+2560*1664*3);
  ppm.set(header);
  for (let i=0,j=header.length;i<rgba.length;i+=4) {
    ppm[j++] = rgba[i];
    ppm[j++] = rgba[i+1];
    ppm[j++] = rgba[i+2];
  }
  return [...new Uint8Array(await crypto.subtle.digest('SHA-256',ppm))]
    .map(v => v.toString(16).padStart(2,'0')).join('');
});
const state = page => page.evaluate(() => ({...document.querySelector('canvas').dataset}));

async function next(page,op){
  const old=+(await state(page)).frame;
  await op();
  await page.waitForFunction(old=>+document.querySelector('canvas').dataset.frame>old,old,{timeout:60000});
}

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined});
  try {
    const ctx=await browser.newContext({offline:true,viewport:{width:1280,height:832}});
    const errors=[];
    ctx.on('request',req=>{if(/^https?:/.test(req.url())) errors.push('network access');});
    let tab,clock;
    for(const [name,ms,x,y,z] of views) {
      if(ms!==clock) {
        if(tab) await tab.close();
        tab=await ctx.newPage();
        tab.on('pageerror',e=>errors.push(e.message));
        await tab.goto(url+'#view='+[ms,x,y,z].join(','),{timeout:90000});
        await tab.waitForFunction(()=>document.querySelector('canvas').dataset.frame,null,{timeout:90000});
        assert.equal(await digest(tab),plain[name],name+' original');
        await next(tab,()=>tab.setInputFiles('#ground-file',resolve(zip)));
        clock=ms;
      } else {
        await next(tab,()=>tab.evaluate(v=>jump('personal',v),[+x,+y,+z]));
      }
      const s=await state(tab);
      assert.deepEqual([s.ms,s.east,s.north,s.zoom],[ms,x,y,z]);
      assert.equal(s.material,'1',await tab.textContent('#ground-info'));
      assert.equal(await digest(tab),fine[name],name+' enhanced');
      console.log('match',name);
    }
    const end=views.at(-1)[0];
    await next(tab,()=>tab.setInputFiles('#ground-file',{name:'bad.zip',mimeType:'application/zip',buffer:Buffer.alloc(22)}));
    assert.equal(await digest(tab),fine[end]);
    assert.match(await tab.textContent('#ground-info'),/unchanged/);
    // Compare identical held frames at the material cutoff and in the 128 m view. Return
    // to the original pose to catch stale page or frame reuse after a zoom.
    const [,held,ex,ny,nearZoom]=views.at(-1);
    const atZoom=async(z,material)=>{
      await next(tab,()=>tab.evaluate(v=>jump('personal',v),[+ex,+ny,z]));
      const s=await state(tab);
      assert.deepEqual([s.ms,s.east,s.north,s.zoom,s.material],[held,ex,ny,String(z),material]);
      return digest(tab);
    };
    const wide=new Map();
    for(const z of [210,38]) wide.set(z,await atZoom(z,'1'));
    assert.equal(await atZoom(+nearZoom,'1'),fine[end],end+' zoom return');
    await next(tab,()=>tab.evaluate(()=>document.querySelector('#ground-clear').click()));
    assert.equal((await state(tab)).material,'0');
    assert.equal(await digest(tab),plain[end]);
    for(const [z,pixels] of wide) {
      assert.equal(await atZoom(z,'0'),pixels,'wide terrain changed at '+z);
    }
    assert.equal(await atZoom(+nearZoom,'0'),plain[end],end+' regional return');
    assert.deepEqual(errors,[]);
    console.log('Invalid file retained the active pack. Removal restored the original. No network requests.');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
