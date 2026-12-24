/* Smoke-test the self-contained HTML, including the real software rasterizer.
 * Use a minimal DOM so testing does not launch a browser or touch an emulator. */
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const page=fs.readFileSync(process.argv[2],"utf8");
const source=page.split('<script>')[1].split('</script>')[0];
const nodes=new Map(),options=[],images=[];
const node=()=>({
    value:'',append(){},add(option){options.push(option.value); if(!this.value)this.value=option.value},
    getContext(){ const index=images.length;images.push(null);return {putImageData(img){images[index]=img.data.slice()}} }
});
function getElementById(id){if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)}
getElementById("speed").value="1"; getElementById("angle").value="-90";
let callback;
const context=vm.createContext({
    atob,performance,document:{getElementById,createElement:node},
    Option:class {constructor(label,value){this.value=value}},
    ImageData:class {constructor(w,h){this.data=new Uint8ClampedArray(w*h*4)}},
    requestAnimationFrame:fn=>{callback=fn}
});
vm.runInContext(source,context);
assert.equal(images.length,3);
assert.equal(options.length,55);
for (const act of options) {
    const selection=getElementById('move');
    selection.value=act;selection.onchange();
    const range=getElementById('tick');
    range.value=Math.floor(+range.max/2);range.oninput();
    for (const pixels of images) {
        let count=0;
        for(let index=0;index<pixels.length;index+=4)
            if(pixels[index+2]-pixels[index]!==22 || pixels[index+1]-pixels[index]!==9) count++;
        assert(count>500,act+' has no visible fighter');
    }
}
getElementById('wide').onclick();
getElementById('taunt').onclick();
getElementById('angle').value='90';getElementById('angle').onchange();
assert.equal(getElementById('move').value,'TAUNT');
const compare=getElementById('compare');
if(!compare.hidden){
    const saved=images[0],tick=getElementById('tick').value;
    compare.onclick();
    assert.equal(getElementById('tick').value,tick);
    assert.notDeepEqual(saved,images[0]);
    compare.onclick();
    assert.deepEqual(saved,images[0]);
}
assert.deepEqual([...new Set(vm.runInContext('sequence.map(x=>x[0])',context))].sort(),options.filter(x=>x!=='REST').sort());
getElementById('all').onclick();
assert.equal(getElementById('move').value,'MENU_WAIT');
vm.runInContext('advance(sequence[0][1]);update()',context);
assert.equal(getElementById('move').value,'MENU_SELECTED');
getElementById('all').onclick();
const start=performance.now();
for(let tick=1;tick<=61;tick++)callback(start+tick*1000/60);
getElementById('play').onclick();getElementById('prev').onclick();getElementById('next').onclick();
assert.equal(getElementById('play').textContent,'Play');
console.log("Rendered 54 actions and rest on three bodies. Camera, taunt, zoom, timeline and play controls passed.");
