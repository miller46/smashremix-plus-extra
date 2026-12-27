// Replay both local pages against a minimal DOM, using their embedded renderer.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
function test(filename, hash) {
    const html = fs.readFileSync(path.join(process.argv[2],filename),'utf8');
    const nodes = {}, options = [], visible = [0,0];
    const get = id => nodes[id] ??= {
        value:'', add(option){ options.push(option.value) },
        get selectedIndex(){return options.indexOf(this.value)}
    };
    get('speed').value='1';
    get('angle').value='-90';
    const canvases=visible.map((_,i)=>({ getContext(){return {
        createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4)}},
        putImageData(img) {
            let count=0;
            const pixels=img.data;
            for(let j=0;j<pixels.length;j+=4) {
                if(pixels[j+2]-pixels[j]!==22 || pixels[j+1]-pixels[j]!==9) count++;
            }
            visible[i]=count;
        }
    }}}));
    let next, time=0;
    const context=vm.createContext({
        atob, performance:{now:()=>time}, location:{hash},
        document:{getElementById:get, querySelectorAll:()=>canvases, addEventListener(){}},
        Option:class {constructor(label,value){this.value=value}},
        requestAnimationFrame:fn=>{next=fn}
    });
    vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
    if(hash) {
        assert.equal(get('move').value,hash.slice(1));
        assert.equal(options.length,63);
    }
    for (const key of options) {
        get('move').value=key;
        get('move').onchange();
        const seek=get('time');
        seek.value=Math.floor(seek.max/2);
        seek.oninput();
        assert(visible[1]>400,key+' is empty');
        if(!get('left').hidden) assert(visible[0]>400,'Comparison '+key+' is empty');
    }
    get('all').onclick();
    const opening=get('move').value;
    time=1000/30;
    next(time);
    assert.equal(Number(get('time').value),2);
    get('next').onclick();
    assert.notEqual(get('move').value,opening);
    get('angle').value='90';
    get('angle').onchange();
    get('play').onclick();
    assert.equal(get('play').textContent,'Play');
    console.log(filename, options.length,'selections, playback, pause, seek, camera and advance passed');
}
test('index.html','#DSP_GROUND');
test('reactions.html','');
