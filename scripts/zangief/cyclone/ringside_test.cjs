// Exercise the actual inline rasterizer, playback clock and buttons outside the game.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
assert.equal(process.env.BLITZ_HEAVY_LOCK_HELD,'1');
const html=fs.readFileSync(process.argv[2],'utf8');
const src=html.split('<script>')[1].split('</script>')[0];
let cycle, pixels;
const canvas={createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
  putImageData:buf=>{pixels=Buffer.from(buf.data)}};
const buttons=[],fields={};
const document={
  getElementById:id=>fields[id]??={value:id==='speed'?.5:0},
  createElement:()=>({setAttribute(){}}),
  querySelectorAll:()=>buttons,
  querySelector:s=>s==='canvas'?{getContext:()=>canvas}:{append:b=>buttons.push(b)}
};
vm.runInNewContext(src,{document,atob,performance,requestAnimationFrame:fn=>cycle=fn});
const solo=process.argv[2].endsWith('Playtest.html');
assert.equal(buttons.length,solo?6:4);
for(const btn of buttons) {
  btn.onclick();
  cycle(performance.now()+80);
  assert.ok(+fields.time.value>0);
  fields.time.oninput({target:{value:fields.time.max}});
  const tick=+fields.time.value,final=pixels;
  fields.version.value=1; fields.version.onchange();
  assert.equal(+fields.time.value,tick);
  if(!solo && btn!==buttons[3])assert.ok(!pixels.equals(final));
  fields.version.value=0; fields.version.onchange();
  assert.ok(pixels.equals(final));
  fields.prev.onclick();assert.equal(+fields.time.value,tick-1);
  fields.next.onclick();assert.ok(pixels.equals(final));
  fields.angle.onclick();assert.ok(!pixels.equals(final));
  fields.front.onclick();fields.side.onclick();assert.ok(pixels.equals(final));
  fields.next.onclick();assert.equal(+fields.time.value,0);
  if(solo){
    fields.time.oninput({target:{value:[14,12,25,15,15,23][buttons.indexOf(btn)]}});
    const shot=pixels;
    fields.version.value=1;fields.version.onchange();
    assert.ok(!pixels.equals(shot),btn.textContent);
    fields.version.value=0;fields.version.onchange();
    fields.time.oninput({target:{value:0}});
  }
  fields.play.onclick();
  console.log(btn.textContent, tick+1,'frames OK');
}
