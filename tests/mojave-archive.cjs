'use strict';
// Run after extracting the public archive. The isolated browser reads
// exactly the same files the user can select in the Terrain directory.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const folder = path.resolve(process.argv[2]);
const layers = path.join(folder, 'Terrain');
const selection = fs.readdirSync(layers)
  .filter(s => s.endsWith('.bin') || s.endsWith('.mjz'))
  .sort().map(s => path.join(layers, s));
assert.equal(selection.length, 246);

async function draw(p) {
  await p.waitForFunction(() => ready && !busy && !submitted && !queued && $('cover').hidden);
  return p.evaluate(async () => {
    const raw = scene.getImageData(0,0,2560,1664).data;
    const hash = await crypto.subtle.digest('SHA-256', raw);
    return [layers, view.enabled, view.scale, view.east, view.north,
      Array.from(new Uint8Array(hash)).join('.'), $('tenState').textContent];
  });
}

async function test() {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH});
  const errors = [];
  try {
    const p = await browser.newPage({offline:true, timezoneId:'Asia/Tokyo',
      viewport:{width:1366,height:888}});
    p.on('request', r => { if (/^https?:/.test(r.url())) errors.push(r.url()); });
    p.on('pageerror', e => errors.push(e.message));
    await p.goto(pathToFileURL(path.join(folder, 'Choose.html')).href);
    await p.waitForSelector('#choose');
    await p.setInputFiles('#file', selection);
    const start = await draw(p);
    assert.deepEqual(start.slice(0,2),[29,29]);
    assert.match(start[6], /240 selected/);
    await p.fill('#date','2026-12-28');
    await p.fill('#time','10:00');
    await p.press('#time','Tab');
    await p.click('#roads');
    await p.selectOption('#where','-20');
    const detail = await draw(p);
    assert.deepEqual(detail.slice(0,5),[29,29,8,500220,4026200]);
    assert.match(detail[6], /240 selected .* 1 in view/);
    await p.click('#info');
    await p.click('#ten');
    assert.notEqual((await draw(p))[5],detail[5]);
    await p.click('#ten');
    assert.deepEqual(await draw(p),detail);
    await p.click('#dismiss');
    await p.setViewportSize({width:440,height:850});
    await p.click('#minus');
    assert.equal((await draw(p))[2],10);
    await p.click('#plus');
    assert.deepEqual(await draw(p),detail);
    await p.reload();
    await p.waitForSelector('#choose');
    assert.deepEqual(errors,[]);
    console.log('246 files in one offline selection, 240 sections, Panamint comparison, resize, zoom reversal, reload passed');
  } finally { await browser.close(); }
}
test().catch(e=>{console.error(e);process.exitCode=1;});
