const fs = require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(process.argv[2]+'/index.html','utf8')
const src=html.split('<script>')[1].split('</script>')[0];
let cb, elements={}, images=0, clock=0;
function context(){return {createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}},putImageData(buf){assert(buf.data.length);images++}}}
const env={atob,performance:{now(){return clock}},requestAnimationFrame(f){cb=f},
  Option:function(lbl,val){this.value=val},document:{getElementById(k){return elements[k]??=( {value:k=='angle'?-90:1,getContext:context,options:[],add(o){this.options.push(o.value)}} )},querySelectorAll(){return []}}};
// Run the same renderer as the page. Repeated per-pixel Math lookups through
// a contextified global can otherwise dominate the whole build.
vm.compileFunction(src,[...Object.keys(env),'process','module','require'])(...Object.values(env));
assert(elements.moves.options.length===28);
for(let slot of elements.moves.options){
  elements.moves.value=slot;elements.moves.onchange();
  assert.equal(elements.prior.hidden,slot==='SLAP');
  for(let t=0;t<=elements.timeline.max;t++){clock+=1000/60;cb(clock)}
  elements.timeline.value=3;elements.timeline.oninput();elements.next.onclick();assert.equal(elements.timeline.value,4);
  elements.front.onclick();elements.side.onclick();
  elements.play.onclick();
}
console.log(images,'paint calls for',elements.moves.options.length,'clips')
