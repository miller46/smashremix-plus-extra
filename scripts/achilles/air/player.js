const $=s=>document.querySelector(s);
const canvas=$('canvas'),g=canvas.getContext('2d'),layer=document.createElement('canvas'),ctx=layer.getContext('2d');
const play=$('#play'),scrub=$('#scrub');
const roster=[
 ['NAIR','Nair','Bronze wheel','He whips the shield and the spear around his body. Each opponent can take one hit during the turn.'],
 ['FAIR','Fair','Break and thrust','A short shield bump opens a lane for a second, longer stab. The point catches opponents just below him.'],
 ['BAIR','Bair','Blindside','He looks back, throws out the shield for balance and drives the blunt end behind him. Only the rear strike deals damage.'],
 ['UAIR','Up air','Crescent','The spear sweeps overhead through a backflip. Clear the space above him with the point, then tuck behind the shield.'],
 ['DAIR','Down air','Plunging point','He tucks his legs, raises the shield and drives the spear down. Only the tip spikes. The shaft sends opponents up and away.']
];
const views=['In flight','Landing','Z-cancel'];
let current=3,variant=0,az=-62,i=0,seq=[],playing=true,base=0,frac=0,touch=null;
function timeline(m,k=0){
 const rows=[],slot=roster[m][0],info=record.moves[slot];
 const end=k?[15,15,12,18,21][m]:info.n;
 function add(name,t,time){
   const r=record.moves[name],boxes=r?.contacts[t]||[];
   const falling=name==='FALL_AERIAL';
   const airborne=falling||name===slot;
   const lag=name===slot&&t>=info.marks.LAG_ON&&t<info.marks.LAG_OFF;
   const phase=falling?'Drift':name==='IDLE'?'Guard':!airborne?k===2?'Z-cancel':'Landing':
         boxes.length?m===1&&t<6?'Check':m===1?'Stab':'Active':
         t<info.marks.HIT_ON?'Windup':m===1&&t<9?'Draw':lag?'Recovery':'Autocancel';
   const cues=(r?.cues||[]).filter(c=>c[1]==='GFX'&&c[0]===t);
   const dt=k?Math.max(0,end-time):null;
   const u=Math.max(0,Math.min(1,(time+10)/(end+16)));
   const pan=[0,103,-81,22,19][m]*(-Math.cos(2*Math.PI*u));
   rows.push({m,slot:name,key:name+t,t,dt,pan,phase,cues,boxes,lag,airborne});
 }
 for(let t=-10;t<0;t++)add('FALL_AERIAL',24+t,t);
 for(let t=0;t<end;t++)add(slot,t,t);
 if(!k){
   for(let t=0;t<14;t++)add('FALL_AERIAL',t,end+t);
 }else{
   const name=k===1?'LANDING_'+slot:'LANDING_LIGHT',n=k===1?record.moves[name].n:11;
   for(let t=0;t<n;t++)add(name,t,end+t);
   for(let t=0;t<12;t++)add('IDLE',t,end+n+t);
 }
 return rows;
}
const damage=(n,pct)=>n+Math.ceil(n*pct/400);
const power=(b,pct)=>damage(b[9],pct);
function camera(W,H,m,a){
 const rad=a*Math.PI/180,s=Math.sin(rad),c=Math.cos(rad);
 const height=[980,1050,970,1500,1450][m],width=[1550,1830,1850,1790,1430][m];
 const scale=Math.min(W/width,H/height);
 const center=[0,186,-80,51,56][m];
 const baseline=Math.min(H*.91,H*.5+scale*[389,395,379,483,277][m]);
 const level=Math.min(H*.91,H*.5+scale*437);
 function view(r){return -s*(r.pan-center)}
 function origin(r){
   if(r.dt===null)return baseline;
   const u=Math.max(0,1-r.dt/8);
   return baseline+(level-baseline)*u*u;
 }
 function world(r,j,xyz){
   const b=actor.frames[r.key][j-4];
   const [x,y,z]=b.map(v=>v[0]*xyz[0]+v[1]*xyz[1]+v[2]*xyz[2]+v[3]);
   return [W/2+(x*c-z*s+view(r))*scale,origin(r)-y*scale];
 }
 return {view,world,scale,origin,s,c};
}
function paint(rows,idx,a,pct=0,boxes=false,film=false){
 const W=canvas.width,H=canvas.height,row=rows[idx],m=row.m;
 const {view,world,scale,origin,s,c}=camera(W,H,m,a);
 const ground=origin(row),floor=row.dt===null?H+400:ground+row.dt*73*scale;
 const offset=view(row),ox=W/2+offset*scale;
 g.clearRect(0,0,W,H);
 const grad=g.createRadialGradient(W*.51,H*.50,15,W*.5,H*.5,Math.max(W*.58,H*.72));
 grad.addColorStop(0,'#2b4260');grad.addColorStop(1,'#152237');g.fillStyle=grad;g.fillRect(0,0,W,H);


 if(floor<H+10){
   g.fillStyle='#111f32';g.fillRect(0,floor,W,H-floor);g.fillStyle='#71839b';g.fillRect(0,floor,W,1);
   g.fillStyle='#09132277';g.beginPath();g.ellipse(ox,floor,220*scale,14*scale,0,0,Math.PI*2);g.fill();
 }
 const point=(r,j)=>world(r,j,j===16?[0,m===2?310:-436,0]:[9,-64,0]);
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
   const shade=b[1]&&m!==0?'#ff935c':'#ffe59c';
   ring(...dot,b[6]*scale,shade,shade+'3b');
 }
 if(film)return;

 $('#reading').textContent=row.phase+'  ·  '+row.t;
 $('#score').textContent=row.boxes.length?power(row.boxes[0],pct)+'% '+(row.boxes[0][0]===10?m===0?'spin':'rim':m===2?'butt':m===4?'spike':'tip'):'';
 $('#pct').value=pct+'%';
 $('#counter').value=(idx+1)+' / '+rows.length;
 scrub.value=idx;
}
function render(){
 if(!seq.length)return;
 const pct=Number($('#damage').value);
 paint(seq,i,az,pct,$('#boxes').checked);
 const percent=(...a)=>a.map(n=>damage(n,pct)+'%').join(' / ');
 $('#window').textContent=[
   'Spin  '+percent(9),'Rim  '+percent(3)+'  ·  Tip / shaft  '+percent(11,7),
   'Butt / shaft  '+percent(14,9),'Tip / shaft  '+percent(12,8),
   'Spike / shaft  '+percent(16,9)
 ][current];
 $('#description').textContent=roster[current][3];
 const name=roster[current][0],r=record.moves[name],lag=record.moves['LANDING_'+name].n;
 $('#note').textContent='Aerial '+r.n+' ticks   ·   Landing '+lag+' ticks   ·   Autocancel from tick '+r.marks.LAG_OFF;
}
function mark(group,k){group.forEach((b,n)=>b.setAttribute('aria-pressed',n===k))}
const tabs=roster.map(([,text],m)=>{
 const b=document.createElement('button');b.textContent=text;
 b.onclick=()=>choose(m);$('nav').appendChild(b);return b;
});

function choose(m,k=variant){
 current=m;variant=k;mark(tabs,m);
 $('#title').textContent=roster[m][2];
 const list=$('#variants');list.replaceChildren();
 views.forEach((text,j)=>{
   const b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',k===j);
   b.onclick=()=>choose(current,j);list.appendChild(b);
 });
 seq=timeline(m,k);
 const rail=$('#rail');rail.replaceChildren();
 for(const r of seq){
   const div=document.createElement('span');div.style.background=r.boxes.length?'#ffcd78':r.lag?'#807467':!r.airborne&&r.slot!=='IDLE'?'#82d8dc':'#364961';
   rail.appendChild(div);
 }
 i=playing?0:seq.findIndex(r=>r.boxes.length);
 frac=0;scrub.max=seq.length-1;render();
}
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
resize();choose(3);angle(-62);window.onresize=resize;run(true);requestAnimationFrame(animate);
