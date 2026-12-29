'use strict';
// Average the same ACM/DQF samples as tools/weather/earth_clouds.py. These
// are quarter-degree cover percentages, not colours or displayed imagery.
function earthWestMask(acm,dqf,start,signal) {
  const width=384, height=160, samples=new Uint8Array(width*height).fill(255);
  // The decoder checked the GRS80 projection, sweep, pixel scale and origin.
  const A=6378137, H=35786023, eg=(2-1/298.257222101)/298.257222101;
  const step=Math.fround(.000056), x0=Math.fround(-.069972), y0=Math.fround(.128212);
  const radians=Math.PI/180;
  const cx=new Float64Array(width*11), sx=new Float64Array(width*11);
  for (let x=0; x<width; x++) for (let i=0; i<11; i++) {
    const lon=(x*.25-48+(i===0 ? -.125 : i===10 ? .125 : (i-5)/36))*radians;
    cx[x*11+i]=Math.cos(lon);
    sx[x*11+i]=Math.sin(lon);
  }
  const radius=new Float64Array(11), z=new Float64Array(11);
  function pixel(i,j) {
    const dx=H+A-radius[j]*cx[i];
    const px=Math.floor((Math.atan2(radius[j]*sx[i],Math.sqrt(dx*dx+z[j]*z[j]))-x0)/step+.5);
    const py=Math.floor((y0-Math.atan2(z[j],dx))/step+.5);
    return px<0 || px>=2500 || py<0 || py>=1500 ? -1 : 2500*py+px;
  }
  let count=0;
  for (let y=0; y<height; y++) {
    signal?.throwIfAborted();
    for (let j=0; j<11; j++) {
      const lat=(54-y*.25+(j===0 ? -.125 : j===10 ? .125 : (j-5)/36))*radians;
      const s=Math.sin(lat), r=A/Math.sqrt(1-eg*s*s);
      radius[j]=r*Math.cos(lat);
      z[j]=r*(1-eg)*s;
    }
    for (let x=0; x<width; x++) {
      const i=x*11, p=pixel(i+5,5);
      if (p<0 || dqf[p]!==0 || acm[p]>3 || pixel(i,0)<0 || pixel(i+10,0)<0 ||
          pixel(i,10)<0 || pixel(i+10,10)<0) continue;
      let valid=0, cloudy=0;
      for (let j=1; j<=9; j++) for (let k=i+1; k<=i+9; k++) {
        const t=pixel(k,j);
        if (t<0 || dqf[t]!==0 || acm[t]>3) continue;
        valid++;
        if (acm[t]>=2) cloudy++;
      }
      if (valid>=73) {
        samples[y*width+x]=Math.round(100*cloudy/valid);
        count++;
      }
    }
  }
  return count ? {samples,start} : undefined;
}

// Preserve ECM1's original publication-time contract. A late file can
// answer a historical query, with its own ECW1 tag and receipt second.
function earthMaskPacket(samples,request,observed,start,posted,received,latest) {
  const late=posted>request;
  requireGrid(samples instanceof Uint8Array && samples.length===61440 &&
    [request,observed,start,posted,received].every(Number.isSafeInteger) &&
    observed>=1672855200 && start<observed && observed-start<=300 &&
    posted>=observed && posted<=received && received<4102444800 &&
    observed<=request && request-observed<=1200 && (!latest || !late));
  const body=new Uint8Array(61508), view=new DataView(body.buffer);
  const header=[late ? 0x31574345 : 0x314d4345,61508,4326,384,160,4,1,18,
    request,observed,observed+1201,start,posted,late ? 2 : +latest,late ? received : 1420,late ? 0 : 144];
  header.forEach((v,i)=>view.setUint32(i*4,v,true));
  body.set(samples,64);
  return sealCloudPacket(body);
}

async function earthObservation(request,latest,signal) {
  if (request<1672855200 || request*1000>Date.now()) return null;
  const result=await WeatherArchive.read(request*1000,{signal,live:latest,west:earthWestMask});
  const {observed,arrival}=result.cloud;
  const received=Math.floor(Date.now()/1000);
  requireGrid(result.mask===4 && result.when===request && arrival<=received);
  const west=result.west && earthMaskPacket(result.west.samples,request,observed,
    result.west.start,arrival,received,latest);
  return {fine:result.data,west,observed,arrival,received,latest};
}
