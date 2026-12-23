const $=q=>document.querySelector(q);
const canvas=$('canvas'),ctx=canvas.getContext('2d'),layer=document.createElement('canvas');
const scrub=$('#scrub'),play=$('#play');
const moves=[
 ['TAUNT','Taunt','The war drum',-66,'Two fast knocks. He draws back for the third, then dares you to come closer.'],
 ['ENTRY','Entrance','First to the fight',-76,'He lands behind the shield, skids to one knee and looks up before his body follows.'],
 ['WIN_1','Win I','Battle cry',-46,'He coils over the shield and throws his head back, spear high and chest wide open.'],
 ['WIN_2','Win II','Who’s next?',23,'One turn of the spear, one long step, then the point stays trained on the next challenger.'],
 ['WIN_3','Win III','Claim the ground',-12,'He stamps the spear into the ground and drives the winged shield up beside his face.']
];
const entry={...actor.marks.ENTRY_START,...Object.fromEntries(Object.entries(actor.marks.ENTRY_END).map(([k,v])=>[k,90+v]))};
const markers=i=>i===1?entry:actor.marks[moves[i][0]];
const slot=(i,t)=>i===1?(t<90?'ENTRY_START'+t:'ENTRY_END'+(t-90)):moves[i][0]+t;
const sounds=Object.keys(actor.rim).map(Number);
let selected=0,az=0,frame=0,playing=false,last=0,phase=0,drag=null,audio,buffer;
$('#sound').onchange=async()=>{
 if(!$('#sound').checked)return;
 audio??=new AudioContext();
 await audio.resume();
 buffer??=await audio.decodeAudioData(Uint8Array.from(atob(actor.ring),c=>c.charCodeAt(0)).buffer);
 if(!selected){frame=0;run(true)}
};
function ring(){
 if(!buffer||!$('#sound').checked)return;
 const source=audio.createBufferSource(),volume=audio.createGain();
 volume.gain.value=.5;source.buffer=buffer;source.connect(volume);volume.connect(audio.destination);source.start();
}
function paint(g,i,t,angle,w,h,heat=0,fx=true){
 const a=angle*Math.PI/180,s=Math.sin(a),c=Math.cos(a);
 const maxY=[1000,1330,1110,1070,1160][i];
 const ground=h*.923,offset=s*[143,-90,0,45,0][i];
 const scale=Math.min(h*.84/maxY,w/(i===1?1890:i===0?1500:i===3?1750:1300));
 const pose=slot(i,t);
 if(layer.width!==w||layer.height!==h){layer.width=w;layer.height=h}
 const pixel=draw(actor,{slot:pose,angle,elevation:0,width:w,height:h,scale,ground,offset,heat});
 layer.getContext('2d').putImageData(new ImageData(pixel,w,h),0,0);
 const x=z=>w/2+(offset-z*s)*scale;
 g.save();
 g.strokeStyle='#a5c8ef44';g.lineWidth=1;g.beginPath();g.moveTo(0,ground);g.lineTo(w,ground);g.stroke();
 const k=i===1?Math.max(0,1-t/26):0;
 g.fillStyle='#070f1c88';g.beginPath();g.ellipse(x(-470*k),ground,236*scale*(1-.5*k),22*scale,0,0,7);g.fill();
 g.drawImage(layer,0,0);
 if(fx&&i===0){
   const hit=sounds.find(v=>v<=t&&v>t-7);
   if(hit){
     const [u,v,z]=actor.frames[slot(i,hit)][6].map(r=>actor.rim[hit].reduce((n,q,j)=>n+q*r[j],r[3]));
     g.translate(x(z)+u*c*scale,ground-v*scale);
     const age=(t-hit)/7;
     g.scale(scale,scale);g.rotate(-.22);
     g.globalAlpha=1-age**2;
     for(let j=0;j<8;j++){
       g.fillStyle=j%2?'#ffbb4d':'#fff8d4';
       g.beginPath();g.moveTo(age*78,-8);g.lineTo((j%2?72:116)*(1+age*.23),0);g.lineTo(age*78,8);g.closePath();g.fill();
       g.rotate(Math.PI/4);
     }
   }
 }
 if(fx&&i===1)for(const start of [19,25]){
   const u=(t-start)/14;
   if(u>=0&&u<1){
     g.fillStyle='#f6d998';g.globalAlpha=.46*(1-u);
     for(let j=-3;j<=3;j++){
       g.beginPath();g.ellipse(x((start===19?94:-106)+j*(25+u*69)),
           ground-u*(70-12*Math.abs(j))*scale,(23+32*u)*scale,(9+19*u)*scale,j*.22,0,7);g.fill();
     }
   }
 }
 g.restore();
}
function render(){
 const i=selected,t=Math.min(frame,markers(i).END);
 scrub.value=t;$('#counter').value=t+' / '+markers(i).END;
 $('#reading').textContent=i===1?(t<90?'Entry · 1':'Entry · 2'):moves[i][1];
 const active=Object.entries(markers(i)).filter(([,v])=>v<=t).at(-1);
 $('#score').textContent=active?.[0]??'Ready';
 for(const b of $('#beats').children)b.setAttribute('aria-pressed',+b.dataset.tick===t);
 ctx.clearRect(0,0,canvas.width,canvas.height);
 paint(ctx,i,t,az,canvas.width,canvas.height,$('#heat').checked?1:0,$('#fx').checked);
}
function angle(a){
 az=a;
 for(const b of document.querySelectorAll('[data-a]'))b.setAttribute('aria-pressed',+b.dataset.a===a);
 render();
}
function run(on){playing=on;play.textContent=on?'Pause':'Play';phase=0;last=performance.now()}
function seek(t){run(false);frame=Math.max(0,Math.min(t,markers(selected).END));render()}
function choose(i){
 selected=i;frame=phase=0;
 const [key,name,title,a,description]=moves[i];
 $('#title').textContent=title;$('#description').textContent=description;
 [...$('nav').children].forEach((b,n)=>b.setAttribute('aria-pressed',n===i));
 $('#beats').replaceChildren();$('#rail').replaceChildren();
 const marks=markers(i);
 scrub.max=marks.END;
 for(const [k,t] of Object.entries(marks)){
   if(k==='END')continue;
   const b=document.createElement('button');b.dataset.tick=t;
   b.textContent=k[0]+k.slice(1).toLowerCase()+' · '+t;b.onclick=()=>seek(t);
   $('#beats').append(b);
   const mark=document.createElement('i');mark.style.left=100*t/marks.END+'%';$('#rail').append(mark);
 }
 angle(a);run(true);
}
for(const [i,m] of moves.entries()){
 const b=document.createElement('button');b.textContent=m[1];b.onclick=()=>choose(i);$('nav').append(b);
}
function resize(){
 const ratio=Math.min(1.5,1470/canvas.clientWidth);
 canvas.width=Math.round(canvas.clientWidth*ratio);canvas.height=Math.round(canvas.clientHeight*ratio);render();
}
for(const b of document.querySelectorAll('[data-a]'))b.onclick=()=>angle(+b.dataset.a);
play.onclick=()=>run(!playing);
$('#prev').onclick=()=>seek(+scrub.value-1);$('#next').onclick=()=>seek(+scrub.value+1);
scrub.oninput=()=>seek(+scrub.value);$('#heat').onchange=$('#fx').onchange=render;
canvas.onpointerdown=e=>{drag=[e.clientX,az];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(drag)angle(drag[1]+(e.clientX-drag[0])*.47)};
canvas.onlostpointercapture=()=>drag=null;
window.onkeydown=e=>{
 if(e.target.matches('select,input'))return;
 if(e.code==='Space'){e.preventDefault();run(!playing)}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(+scrub.value+(e.key==='ArrowLeft'?-1:1))}
};
function animate(now){
 if(playing){
   phase+=Math.min(120,Math.max(0,now-last))*.06*Number($('#speed').value);
   if(phase>=1){
     for(let n=Math.floor(phase);n>0;n--){
       frame=(frame+1)%(markers(selected).END+31);
       if(!selected&&sounds.includes(frame))ring();
     }
     phase%=1;render();
   }
 }
 last=now;requestAnimationFrame(animate)
}
resize();choose(0);window.onresize=resize;
if(matchMedia('(prefers-reduced-motion: reduce)').matches)seek(12);
requestAnimationFrame(animate);
