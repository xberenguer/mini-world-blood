'use strict';
// Only the input and the completed 5 x 7 character display cross this boundary.
let wasm, stack, survey, job, screen, retired = false;
const env = {
  bcn_web_read(pointer, length) {
    if (!survey || length !== survey.length) return 0;
    new Uint8Array(wasm.memory.buffer,pointer,length).set(survey);
    survey = null;
    return 1;
  },
  bcn_web_step(pointer, length) {
    if (wasm.asyncify_get_state() !== 2) {
      wasm.asyncify_start_unwind(stack);
      return 0;
    }
    wasm.asyncify_stop_rewind();
    if (length !== 195 || !job) return 0;
    const {ms,commands} = job;
    if (!Number.isSafeInteger(ms) || !Array.isArray(commands) || commands.length > 32 ||
        commands.some(row => !Array.isArray(row) || row.length !== 6 ||
          row.some(entry => !Number.isInteger(entry) || Math.abs(entry)>2147483647))) return 0;
    new Int32Array(wasm.memory.buffer,pointer,length).set([
      Math.floor(ms/86400000),ms%86400000,commands.length,...commands.flat()
    ]);
    return 1;
  },
  bcn_web_show(pointer,length,east,north,zoom,day,offset) {
    if (length !== 2560*1664) throw new Error('Incomplete Barcelona projection.');
    const rgba = new Uint8ClampedArray(wasm.memory.buffer,pointer,length*4);
    const reply = {kind:'frame',ms:job.ms,east,north,zoom,day,offset};
    if (screen) screen.putImageData(new ImageData(rgba,2560,1664),0,0);
    else reply.bytes = rgba.slice();
    postMessage(reply,reply.bytes ? [reply.bytes.buffer] : []);
  }
};

function advance() {
  const status = wasm.bcn_web_run();
  if (wasm.asyncify_get_state() !== 1) {
    throw new Error(status === 1 ? 'Unrecognised Barcelona survey.' : 'Invalid camera or date.');
  }
  wasm.asyncify_stop_unwind();
}

async function decode({size,digest,bytes,href}) {
  if (!Number.isSafeInteger(size) || size<8 || (size>64*1024*1024 && size!==231596235)) throw new Error('Bad survey length.');
  let stream;
  if (href) {
    const url = new URL(href);
    if (url.origin !== self.location.origin || !/\/[a-f0-9]{64}\.gz$/.test(url.pathname)) throw new Error('Invalid survey URL.');
    const response = await fetch(url,{redirect:'error',credentials:'omit',mode:'same-origin'});
    if (!response.ok) throw new Error('Barcelona survey download failed.');
    stream = response.body;
  } else {
    stream = new Blob([bytes]).stream();
  }
  const reader = stream.pipeThrough(new DecompressionStream('gzip')).getReader();
  const raw = new Uint8Array(size);
  let at = 0;
  for (;;) {
    const {value,done} = await reader.read();
    if (done) break;
    if (at+value.length>size) {
      await reader.cancel();
      throw new Error('Oversize city data.');
    }
    raw.set(value,at);
    at += value.length;
  }
  if (at!==size) throw new Error('Incomplete city data.');
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
  if (Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('') !== digest)
    throw new Error('Barcelona integrity check failed.');
  return raw;
}

self.onmessage = async ({data}) => {
  if (retired) return;
  try {
    if (data.kind==='start' && !wasm && data.files.length===2) {
      const [module,raw] = await Promise.all(data.files.map(decode));
      survey = raw;
      screen = data.canvas?.getContext('2d',{alpha:false});
      const init = await WebAssembly.instantiate(module,{env});
      wasm = init.instance.exports;
      wasm.__wasm_call_ctors?.();
      const bytes = 512*1024;
      stack = wasm.blood_alloc(bytes,16) >>> 0;
      if (!stack) throw new Error('Not enough memory for Barcelona.');
      new Uint32Array(wasm.memory.buffer,stack,2).set([stack+8,stack+bytes]);
      advance();
      postMessage({kind:'ready'});
    } else if (data.kind==='view' && wasm) {
      job = data;
      wasm.asyncify_start_rewind(stack);
      advance();
    } else throw new Error('Unexpected viewer command.');
  } catch (e) {
    retired = true;
    postMessage({kind:'error',message:e.message});
  }
};
