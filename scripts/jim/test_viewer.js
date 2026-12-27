// Execute the local viewer against a canvas stub. Does not measure browser performance.
const fs=require('fs'),assert=require('assert'),vm=require('vm')
const page=fs.readFileSync(process.argv[2],'utf8')
let loop,draws=0
const button=()=>({children:[],classList:{toggle(){},remove(){}},append(b){this.children.push(b)},add(){}})
const ids={}
const canvas={getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
    putImageData:img=>{assert(img.data.some(n=>n>240));draws++}}}}
const document={
    querySelectorAll:()=>[canvas,canvas],querySelector:()=>({}),
    getElementById:id=>ids[id]??=(id==='speed'?{value:'1'}:id==='yaw'?{value:'-90'}:button()),
    createElement:()=>button()
}
const context={document,atob,performance:{now:()=>0},Option:function(){},requestAnimationFrame:f=>{loop=f}}
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0],context)
const control=(id)=>ids[id].onclick()
for(const b of ids.shortcuts.children){b.onclick();loop(0)}
control('hold')
let sequence=[]
for(let k=1;k<=32;k++){loop(k*1000/60);sequence.push(+ids.seek.value)}
assert(sequence.slice(13).every(t=>t>=5&&t<=11))
control('hold')
for(let k=33;k<=46;k++)loop(k*1000/60)
control('auto')
assert.equal(ids.clip.value,'MENU_WAIT')
assert(draws>90)
console.log('Viewer launch, shortcuts, ready loop, release and cycle',draws)
