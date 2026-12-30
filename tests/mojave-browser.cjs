'use strict';
// Optional Playwright test on a fresh offline profile.
// node tests/mojave-browser.cjs Regional.html <mojave-fine.bin or mojave-25m.bin> [mojave-material.bin mojave-cover.bin]
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const [page, fine, material, cover] = process.argv.slice(2);
assert.equal(!!material, !!cover);

async function frame(p) {
  await p.waitForFunction(() => ready && !busy && !submitted && !queued && $('cover').hidden);
  return p.evaluate(async () => {
    const rgba = scene.getImageData(0, 0, 2560, 1664).data;
    const raw = await crypto.subtle.digest('SHA-256', rgba);
    return {
      hash:Array.from(new Uint8Array(raw)).join('.'),
      point:$('point').textContent, east:view.east, north:view.north,
      scale:view.scale, time:view.ms, enabled:view.enabled
    };
  });
}

async function run() {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH});
  const errors = [];
  try {
    const p = await browser.newPage({offline:true, timezoneId:'Europe/Madrid',
      viewport:{width:1380, height:940}});
    p.on('request', req => { if (/^https?:/.test(req.url())) errors.push(req.url()); });
    p.on('pageerror', error => errors.push(error.message));
    await p.goto(pathToFileURL(page).href);
    await frame(p);
    await p.selectOption('#where', '-15');
    const base = await frame(p);
    assert.equal(base.point, '11N  516800 E  4021600 N');
    await p.click('#info');
    await p.setInputFiles('#layerFiles', {name:'damaged.bin', mimeType:'application/octet-stream',
      buffer:Buffer.alloc(991296)});
    await p.waitForFunction(() => $('layerState').textContent.includes('damaged'));
    assert.deepEqual(await frame(p), base);
    await p.setInputFiles('#layerFiles', fine);
    const close = await frame(p);
    assert.equal(close.enabled, 4);
    assert.notEqual(close.hash, base.hash);
    await p.click('#dismiss');
    await p.click('#minus');
    const mid = await frame(p);
    assert.equal(mid.point, close.point);
    assert.equal(mid.scale, 35);
    await p.click('#minus');
    const far = await frame(p);
    assert.equal(far.point, close.point);
    assert.equal(far.scale, 50);
    assert.equal(far.north, 4011200, 'visible centre is clipped at the northern edge');
    await p.click('#info');
    await p.click('#fine');
    assert.equal((await frame(p)).hash, far.hash, '50 m keeps the original lighting');
    await p.click('#fine');
    await p.click('#dismiss');
    await p.click('#less');
    await p.click('#more');
    await p.setViewportSize({width:390, height:844});
    await p.click('#plus');
    assert.deepEqual(await frame(p), mid);
    await p.click('#plus');
    assert.deepEqual(await frame(p), close, 'zoom must return to the selected point');
    await p.click('#minus');
    await p.click('#minus');
    await frame(p);
    const box = await p.locator('canvas').boundingBox();
    await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    const selected = await frame(p);
    assert(Math.abs(selected.north - far.north) < 200, 'pointer uses the visible centre');
    const wide = require('node:fs').statSync(fine).size === 176284256;
    if (wide) {
      for (const [choice, east, north] of [['-16',593746,3946809], ['-17',633307,3788310],
                                          ['-18',666078,3814934]]) {
        await p.selectOption('#where', choice);
        const original = await frame(p);
        assert.equal(original.east, east);
        assert.equal(original.north, north);
        assert.equal(original.scale, 25);
        for (const s of [20, 15, 10, 8]) {
          await p.click('#plus');
          const now = await frame(p);
          assert.equal(now.scale, s);
          assert.equal(now.point, original.point);
        }
        assert(await p.isDisabled('#plus'));
        for (let i = 0; i < 4; i++) await p.click('#minus');
        assert.deepEqual(await frame(p), original);
      }
    }
    if (cover) {
      await p.selectOption('#where', '-14');
      const plain = await frame(p);
      await p.click('#info');
      await p.setInputFiles('#layerFiles', cover);
      await p.waitForFunction(() => $('layerState').textContent.includes('mojave-material.bin'));
      assert.deepEqual(await frame(p), plain, 'colour residual requires its parent');
      await p.setInputFiles('#layerFiles', [cover, material]);
      const full = await frame(p);
      assert.equal(full.enabled, 13);
      await p.click('#cover25');
      const fifty = await frame(p);
      assert.equal(fifty.enabled, 5);
      assert.notEqual(fifty.hash, full.hash);
      await p.click('#cover25');
      await p.click('#ground');
      assert.equal((await frame(p)).hash, plain.hash);
      assert(await p.isDisabled('#cover25'));
      await p.click('#ground');
      assert.deepEqual(await frame(p), full, 'ground restores its previous detail level');
      await p.click('#dismiss');
      await p.click('#minus');
      await p.click('#minus');
      const wideView = await frame(p);
      assert.equal(wideView.scale, 50);
      await p.click('#info');
      await p.click('#cover25');
      assert.equal((await frame(p)).hash, wideView.hash, 'no residual at 50 m');
      await p.click('#cover25');
      await p.click('#dismiss');
      await p.click('#plus');
      await p.click('#plus');
      assert.deepEqual(await frame(p), full);
    }
    await p.reload();
    assert.equal((await frame(p)).enabled, 0, 'reload releases optional files');
    assert.deepEqual(errors, []);
    console.log(wide ? 'MJF2' : 'MJF1', 'offline zoom, clock, pointer, resize, retry and restart passed');
  } finally {
    await browser.close();
  }
}

run().catch(error => { console.error(error); process.exitCode = 1; });
