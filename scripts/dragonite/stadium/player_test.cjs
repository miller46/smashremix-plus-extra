// Exercise the actual offline viewer script without a browser or game emulator.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
if(process.env.BLITZ_HEAVY_LOCK_HELD!=='1') throw Error('Use the project heavy job runner');
const path=require('path').join('artifacts/dragonite/stadium',process.argv[2],'index.html');
const source=fs.readFileSync(path,'utf8').split('<script>')[1].split('</script>')[0];
let frames=0, polygons=0;
const noop=()=>{};
const canvas={createImageData:(x,y)=>({data:new Uint8ClampedArray(4*x*y)}),
    putImageData(im){ assert(im.data[3]===255);frames++ },
    fill(){polygons++},fillText:noop,beginPath:noop,closePath:noop,lineTo:noop,save:noop,restore:noop,translate:noop,rotate:noop,scale:noop,fillRect:noop};
const ids={};
const elem=id=>({value:({speed:'1',aim:'0'})[id]||'',style:{},append:noop,getContext:()=>canvas});
const world={Math,Uint8Array,Uint8ClampedArray,Float32Array,document:{getElementById:id=>ids[id]??=elem(id),createElement:elem,querySelectorAll:()=>[]},
    Option:function(){},matchMedia:()=>({matches:false}),atob,requestAnimationFrame:noop,assert};
const checks=`
const slots=Object.keys(cfg.actors[0].clips);
assert.equal(slots.length,67);
for(const action of slots){
    menu.value=action; select();
    time.value=+time.max; time.oninput();
    assert.equal(+time.value,cfg.actors[0].clips[action].n-1);
    if(cfg.actors.length>1){
        $('both').checked=true;$('both').onchange();
        $('both').checked=false;
    }
}
menu.value='RAGE_GROUND';select();
for(const height of [-80,0,80]){aim.value=height;aim.onchange()}
if(cfg.actors.length>1){
    $('both').checked=true;
    for(const n of [14,16,18,20,22,24,26,28]){
        time.value=n;time.oninput();
    }
    $('both').checked=false;
    time.value=20;time.oninput();
}
toggle(true);animate(50);animate(100);
assert.equal(time.value,23);
$('tour').checked=true;$('tour').onchange();
assert.equal(menu.value,'MENU_SELECTED');
for(let i=1;i<=cfg.sequence.length;i++){
    t=+time.max-0.5;animate(100+i*17);
    assert.equal(menu.value,cfg.sequence[i%cfg.sequence.length]);
}
`;
vm.runInNewContext(source+'\n'+checks,world);
assert(frames>134 && polygons>0);
console.log('Player passed all 67 actions, scrub, angle, comparison when present, shot, speed clock.',frames,'canvas writes and',polygons,'fire triangles.');
