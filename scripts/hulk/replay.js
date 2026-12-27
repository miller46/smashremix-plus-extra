'use strict';
// Exercise both canvases and the 60 Hz playback clock in the generated viewers.
// This checks the offline rasterizer, without starting a game or a browser.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const files=process.argv.slice(2);
for(const file of files) {
    const source=fs.readFileSync(file,'utf8').split('<script>')[1].split('</script>')[0];
    const elements={speed:{value:'1'},angle:{value:'-90'}};
    const paints=[0,0];
    const canvas=paints.map((v,i)=>({getContext:()=>({
        createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
        putImageData:frame=>{assert(frame.data.length>0); paints[i]++}
    })}));
    const options=[];
    elements.move={add:q=>options.push(q.value),get selectedIndex(){return options.indexOf(this.value)}};
    let nextFrame,clock=0;
    const doc={
        getElementById:k=>elements[k]||(elements[k]={}),
        querySelectorAll:()=>canvas,
        addEventListener:()=>{}
    };
    const sandbox={document:doc,atob,location:{hash:''},performance:{now:()=>clock},
                   requestAnimationFrame:f=>{nextFrame=f},Option:function(text,value){this.value=value}};
    // Bind the sandbox's own Math once. Repeated context lookups inside
    // the pixel loop cost more than the texture sampling itself.
    vm.runInNewContext("const Math=globalThis.Math;\n"+source,sandbox,{filename:file});
    let ticks=0;
    for(const name of options) {
        elements.move.value=name;
        elements.move.onchange();
        const end=Number(elements.time.max);
        assert(Number.isInteger(end)&&end>=0);
        for(let i=1;i<=end;i++) {
            clock+=1000/60;
            nextFrame(clock);
            ticks++;
        }
        assert(Math.abs(Number(elements.time.value)-end)<=1);
        elements.time.value=0;
        elements.time.oninput();
        assert.strictEqual(elements.play.textContent,'Play');
        elements.play.onclick();
    }
    console.log(file,options.length,'viewer entries',ticks,'scheduled ticks',paints,'draws');
    assert(paints[1]>=ticks);
}
