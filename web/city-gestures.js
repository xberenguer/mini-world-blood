// Shared gesture coordinates use the Blood working frame in both cities.
function point(e) {
  const b = canvas.getBoundingClientRect();
  return [(e.clientX-b.left)*1280/b.width,(e.clientY-b.top)*832/b.height];
}
const touches = new Map();
let tap;
function pinch() {
  const [[x,y],[a,b]] = [...touches.values()];
  return [(x+a)/2,(y+b)/2,Math.max(1,Math.hypot(a-x,b-y))];
}
canvas.onpointerdown = e => {
  if (e.button || touches.size >= 2) return;
  canvas.setPointerCapture(e.pointerId);
  canvas.focus({preventScroll:true});
  touches.set(e.pointerId,point(e));
  tap = touches.size === 1 ? [e.clientX,e.clientY] : null;
};
canvas.onpointermove = e => {
  if (!touches.has(e.pointerId)) return;
  if (tap && Math.hypot(e.clientX-tap[0],e.clientY-tap[1]) < 3) return;
  tap = null;
  const [x,y,d] = touches.size === 1 ? touches.get(e.pointerId) : pinch();
  touches.set(e.pointerId,point(e));
  const [a,b,r] = touches.size === 1 ? point(e) : pinch();
  move(x,y,a-x,b-y,d ? r/d : 1);
};
canvas.onpointerup = e => {
  if (tap && touches.has(e.pointerId)) {
    const [x,y] = point(e);
    move(x,y,640-x,416-y);
  }
  touches.delete(e.pointerId);
  tap = null;
};
canvas.onlostpointercapture = canvas.onpointercancel = e => {
  touches.delete(e.pointerId);
  tap = null;
};
canvas.onwheel = e => {
  e.preventDefault();
  const delta = e.deltaY*(e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1);
  move(...point(e),0,0,Math.exp(clamp(-delta*(e.ctrlKey ? 0.012 : 0.002),-0.65,0.65)));
};
document.onkeydown = e => {
  if ($('about').open || e.metaKey || e.altKey || e.ctrlKey || e.target.matches('select,input,button,a')) return;
  const delta = {ArrowLeft:[120,0],ArrowRight:[-120,0],ArrowUp:[0,90],ArrowDown:[0,-90]};
  if (delta[e.key]) move(640,416,...delta[e.key]);
  else if (['+','='].includes(e.key)) $('in').click();
  else if (e.key === '-') $('out').click();
  else if (e.key === 'Home') $('home').click();
  else if (e.key === ' ') $('pause').click();
  else return;
  e.preventDefault();
};
new ResizeObserver(() => {
  const s = Math.min(main.clientWidth/2560,main.clientHeight/1664);
  canvas.style.width = 2560*s+'px';
  canvas.style.height = 1664*s+'px';
}).observe(main);
