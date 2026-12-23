const $=s=>document.querySelector(s);
const canvas=$('canvas'),g=canvas.getContext('2d'),layer=document.createElement('canvas'),ctx=layer.getContext('2d');
const play=$('#play'),scrub=$('#scrub');
const roster=[
 ['JAB_1','Jab','Rim and point','Punch the shield forward. Tap again for a rising stab as the shield comes back.'],
 ['DASH_ATTACK','Dash','Shield rush','Take the running step straight into the shield. The shield hits first and the spear rides over his shoulder.'],
 ['FTILT','F tilt','Quick thrust','A fast thrust from below the guard. Change the aim to catch a jump or reach a low opponent. The tip hits harder.'],
 ['UTILT','Up tilt','Bronze hook','Dip the shield, then hook it up over the crest to lift an opponent above him.'],
 ['DTILT','Down tilt','Ankle pick','Drop to one knee and flick the point up from the floor to start a juggle.'],
 ['FSMASH','F smash','The kick','Raise the lead knee and drive the sole forward. Strike with the foot for the strongest launch. The shin hits for less.'],
 ['USMASH','Up smash','Crest sweep','Open low, then swing the spear up and over his helmet. Catch a landing with the broad arc.'],
 ['DSMASH','Down smash','Slam and reverse','Hammer the rim down in front, then drive the spear backward at shin height. Each side has its own hit window.']
];
const suffix=['_HIGH','_MID_HIGH','','_MID_LOW','_LOW'];
const aim=['High','Mid-high','Level','Mid-low','Low'];
const options=m=>m===0?['One tap','Two taps']:m===2||m===5?aim:[];
const defaults=[1,0,2,0,0,2,0,0];
let current=5,variant=2,az=-76,i=0,seq=[],playing=true,base=0,frac=0,touch=null;
function timeline(m,k,charged=false){
 const rows=[],s=roster[m][0]+(options(m)===aim?suffix[k]:'');
 const moves=m===0&&k?['JAB_1','JAB_2']:[s];
 function add(slot,t,z=0,pan=0,hold=0){
   const r=record.moves[slot],boxes=r?.contacts[t]||[];
   let phase=!r?slot==='RUN'?'Sprint':'Guard':hold?'Charging':boxes.length?'Active':t<r.marks.HIT_ON?'Windup':'Recovery';
   if(slot==='DSMASH'&&t>=11&&t<16)phase='Reverse';
   const cues=(hold?[]:r?.cues||[]).filter(c=>c[1]==='GFX'&&c[0]===t);
   rows.push({m,slot,key:slot+t,t,z,pan,hold,phase,cues,boxes,charged:m>=5&&charged});
 }
 const rush=m===1;
 for(let t=0;t<12;t++)add(rush?'RUN':'IDLE',t+(rush?8:84),rush?(t-12)*71:0,rush?-204:0);
 for(const slot of moves){
   const r=record.moves[slot],n=m===0&&k&&slot==='JAB_1'?r.marks.CHAIN:r.n;
   for(let t=0;t<n;t++){
     if(charged&&t===r.marks.CHARGE)for(let h=1;h<=60;h++)add(slot,t,0,0,h);
     const z=rush?record.travel[t]:0;
     add(slot,t,z,rush?z*.3-204:0);
   }
 }
 const end=record.travel.at(-1);
 for(let t=0;t<19;t++)add('IDLE',t,rush?end:0,rush?((end*.3)*(1+Math.cos(t*Math.PI/18))*.5-204):0);
 return rows;
}
const power=(b,pct,charge)=>{
 const raw=charge?Math.round(b[9]*1.4):b[9];
 return raw+Math.ceil(raw*pct/400);
};
function camera(W,H,m,a){
 const rad=a*Math.PI/180,s=Math.sin(rad),c=Math.cos(rad);
 const height=[990,1110,990,1080,990,1180,1400,1320][m];
 const width=[1560,1710,1590,1460,1640,1430,1820,1950][m];
 const scale=Math.min(W/width,H/height);
 const center=[144,54,197,80,184,-25,94,12][m];
 const ground=Math.min(H*.916,(H+height*scale*.832)/2);
 function view(r){return -s*(r.pan-center)}
 function world(r,j,xyz){
   const b=actor.frames[r.key][j-4];
   const [x,y,z]=b.map(v=>v[0]*xyz[0]+v[1]*xyz[1]+v[2]*xyz[2]+v[3]);
   return [W/2+(x*c-z*s+view(r))*scale,ground-y*scale];
 }
 return {view,world,scale,ground,s,c};
}
function paint(rows,idx,a,pct=0,boxes=false,film=false){
 const W=canvas.width,H=canvas.height,row=rows[idx],m=row.m;
 const {view,world,scale,ground,s,c}=camera(W,H,m,a);
 const offset=view(row),ox=W/2+offset*scale;
 g.clearRect(0,0,W,H);
 const grad=g.createRadialGradient(W*.51,H*.50,15,W*.5,H*.5,Math.max(W*.58,H*.72));
 grad.addColorStop(0,'#2b4260');grad.addColorStop(1,'#152237');g.fillStyle=grad;g.fillRect(0,0,W,H);

 g.fillStyle='#111f32';g.fillRect(0,ground,W,H-ground);g.fillStyle='#71839b';g.fillRect(0,ground,W,1);
 g.fillStyle='#3a4b62';
 const unit=187*scale;
 for(let x=(ox+row.z*s*scale)%unit-unit;x<W;x+=unit)g.fillRect(x,ground,1,5);
 g.fillStyle='#09132277';g.beginPath();g.ellipse(ox,ground,252*scale,14*scale,0,0,Math.PI*2);g.fill();
 const point=(r,j)=>world(r,j,j===16?[0,-436,0]:j===10?[9,-64,0]:[25,26,0]);
 function ring(x,y,sz,color,fill){
   g.beginPath();g.arc(x,y,sz,0,2*Math.PI);g.fillStyle=fill;g.fill();
   g.strokeStyle=color;g.lineWidth=1.25;g.stroke();
 }
 function spark(x,y,r,tint){
   g.save();g.translate(x,y);
   const glow=g.createRadialGradient(0,0,.1,0,0,r);
   glow.addColorStop(0,'#fff9dc');glow.addColorStop(.18,tint+'bc');glow.addColorStop(1,tint+'00');
   g.fillStyle=glow;g.fillRect(-r,-r,2*r,2*r);
   g.beginPath();
   for(let k=0;k<16;k++){
     let size=k%2?.085*r:k%4?.46*r:r;
     g.lineTo(Math.cos(k*Math.PI/8)*size,Math.sin(k*Math.PI/8)*size);
   }
   g.closePath();g.fillStyle='#fff9df';g.fill();g.restore();
 }

 if(row.hold){
   const origin=point(row,record.moves[row.slot].contacts[record.moves[row.slot].marks.HIT_ON][0][0]);
   ring(...origin,(152-115*(row.hold%20)/20)*scale,'#ffde9c88','#ffce680d');
 }
 if(row.boxes.length){
   const bone=row.boxes[0][0];
   g.save();g.lineCap='round';
   for(let k=3;k>0;k--){
     g.beginPath();g.moveTo(...point(rows[idx-k],bone));g.lineTo(...point(rows[idx-k+1],bone));
     g.strokeStyle=['','#ffdc8d66','#ffcb7342','#ffcb731a'][k];g.lineWidth=(bone===16?8:20)*scale;g.stroke();
   }
   g.restore();
 }
 const data=draw(actor,{slot:row.key,angle:a,width:W,height:H,ground,scale,offset,elevation:0});
 if(pct){
   const rate=pct<40?4:pct<85?2:1,step=Math.floor(idx/rate)%16;
   const alpha=Math.round((89+43*(.5-.5*Math.cos(2*Math.PI*step/16)))*pct/120)/255;
   for(let j=0;j<data.length;j+=4)if(data[j+3]){
      data[j]+=alpha*(245-data[j]);data[j+1]+=alpha*(28-data[j+1]);data[j+2]+=alpha*(10-data[j+2]);
   }
 }
 ctx.putImageData(new ImageData(data,W,H),0,0);g.drawImage(layer,0,0);
 for(let k=0;k<7&&idx>=k;k++)for(const ev of rows[idx-k].cues){
   const [,_,id,bone]=ev;
   if(id===31&&k<5){
     const flash=point(row,bone);
     spark(...flash,scale*(90-17*k),bone===16?'#b9e6ff':'#ffbb5d');
   }else if(id===18){
     const anchor=W/2+view(rows[idx-k])*scale;
     g.fillStyle='rgba(193,210,234,'+(.19-.025*k)+')';
     for(let n=0;n<6;n++){
       g.beginPath();g.ellipse(anchor+s*(65+23*n+16*k)*scale,ground-(13+5*k+11*Math.cos(n))*scale,
           (13+5*k)*scale,(8+3*k)*scale,0,0,Math.PI*2);g.fill();
     }
   }
 }

 if(boxes)for(const b of row.boxes){
   const dot=world(row,b[0],b.slice(3,6));
   const shade=b[1]?'#ff935c':'#ffe59c';
   ring(...dot,b[6]*scale,shade,shade+'3b');
 }
 if(film)return;
 $('#reading').textContent=row.phase+'  ·  '+(row.hold?row.hold+'/60':row.t);
 $('#score').textContent=row.boxes.length?power(row.boxes[0],pct,row.charged)+'% '+({23:'sole',10:'rim',16:'tip'})[row.boxes[0][0]]:'';
 $('#pct').value=pct+'%';
 $('#counter').value=(idx+1)+' / '+rows.length;
 scrub.value=idx;
}
function render(){
 if(!seq.length)return;
 const pct=Number($('#damage').value);
 paint(seq,i,az,pct,$('#boxes').checked);
 const active=seq.filter((r,n)=>r.boxes.length&&!seq[n-1].boxes.length);
 $('#window').textContent=active.map(r=>{
    const b=r.boxes[0],last=r.boxes.at(-1),damage=k=>power(k,pct,r.charged)+'%';
    const type=({23:'Foot / shin',10:'Shield',16:'Tip / shaft'})[b[0]];
    return type+'  '+damage(b)+(last===b?'':' / '+damage(last));
 }).join('     ·     ');
 $('#description').textContent=(current===0&&!variant?'A short shield punch. Tap A again during the recoil to follow with the spear.':roster[current][3]);
}
function mark(group,k){group.forEach((b,n)=>b.setAttribute('aria-pressed',n===k))}
const tabs=roster.map(([,text],m)=>{
 const b=document.createElement('button');b.textContent=text;
 b.onclick=()=>choose(m);$('nav').appendChild(b);return b;
});
function choose(m,k=defaults[m]){
 current=m;variant=k;mark(tabs,m);
 $('#title').textContent=roster[m][2];
 $('#chargeLabel').style.display=m>=5?'flex':'none';
 const list=$('#variants');list.replaceChildren();
 options(m).forEach((text,j)=>{
   const b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',k===j);
   b.onclick=()=>choose(m,j);list.appendChild(b);
 });
 seq=timeline(m,k,$('#charged').checked);
 i=playing?0:seq.findIndex(r=>r.boxes.length);
 frac=0;scrub.max=seq.length-1;render();
}
$('#charged').onchange=()=>choose(current,variant);
$('#impact').onclick=()=>{
 const a=seq.findIndex((r,n)=>n>i&&r.boxes.length&&!seq[n-1].boxes.length);
 seek(a<0?seq.findIndex(r=>r.boxes.length):a)
};
function angle(a){
 az=a;
 for(const el of document.querySelectorAll('[data-a]'))el.setAttribute('aria-pressed',Number(el.dataset.a)===a);
 render();
}
function size(w,h){
 canvas.width=layer.width=w;canvas.height=layer.height=h;
}
function resize(){
 if(!canvas.clientWidth||!canvas.clientHeight)return;
 const ratio=Math.min(1.5,1470/canvas.clientWidth);
 size(Math.round(canvas.clientWidth*ratio),Math.round(canvas.clientHeight*ratio));render();
}
function run(on){playing=on;play.textContent=on?'Pause':'Play';base=performance.now()}
function seek(t){run(false);frac=0;i=(t+seq.length)%seq.length;render()}
for(const b of document.querySelectorAll('[data-a]'))b.onclick=()=>angle(+b.dataset.a);
play.onclick=()=>run(!playing);$('#prev').onclick=()=>seek(i-1);$('#next').onclick=()=>seek(i+1);scrub.oninput=()=>seek(+scrub.value);
$('#boxes').onchange=render;$('#damage').oninput=render;
canvas.onpointerdown=e=>{touch=[e.clientX,az];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(touch)angle(touch[1]+(e.clientX-touch[0])*.47)};
canvas.onlostpointercapture=()=>touch=null;
window.onkeydown=e=>{
 if(e.target.matches('select,input'))return;
 if(e.code==='Space'){e.preventDefault();run(!playing)}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(i+(e.key==='ArrowLeft'?-1:1))}
};
function animate(now){
 if(playing){
   frac+=Math.min(150,Math.max(0,now-base))*.06*Number($('#speed').value);
   if(frac>=1){i=(i+Math.floor(frac))%seq.length;frac%=1;render()}
 }
 base=now;requestAnimationFrame(animate)
}
resize();choose(5);angle(-76);window.onresize=resize;run(true);requestAnimationFrame(animate);
