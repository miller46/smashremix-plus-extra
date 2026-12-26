/* Exercise the actual inline player without a browser. Canvas output is checked by raster.js. */
const fs=require('fs'),vm=require('vm');
const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const controls={},dummy=()=>{};
let draws=0;
function node(){
 return {children:[],classList:{toggle:dummy},setAttribute:dummy,style:{},selectedIndex:0,value:'-64',
   get selectedOptions(){return[this.options[this.selectedIndex]]},options:[],
   append(n){this.children.push(n);if(n.options?.length)this.options.push(...n.options);else this.options.push(n)},
   add(n){this.options.push(n)},getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
     putImageData(im){if(!im.data[3])throw Error('Blank canvas');draws++},
     fillRect:dummy,lineTo:dummy,moveTo:dummy,arc:dummy,fillText:dummy,fill:dummy,beginPath:dummy,stroke:dummy}}}
}
const document={createElement:node,querySelectorAll:()=>[],getElementById(k){return controls[k]??=node()}};
const choice=document.getElementById('choice');
Object.defineProperty(choice,'value',{get(){return this.selectedOptions[0]?.value}});
const ctx={console,document,atob,requestAnimationFrame:dummy,Option:function(text,value){return {text,value}}};
vm.runInNewContext(script+'\n'+String.raw`
if(recolored.length!==3)throw Error('Wrong number of tinted head tiles');
for(let i=0;i<choice.options.length;i++){
  choice.selectedIndex=i;select();
  t=Math.floor(n/2);color=i%6;show();
  t=n-1;show()
}
console.log('All selectors exercised',choice.options.length);
`,ctx);
console.log('Canvas frames',draws);
