const $=q=>document.querySelector(q),canvas=$('canvas'),g=canvas.getContext('2d');
const play=$('#play'),scrub=$('#scrub');
const layer=document.createElement('canvas'),ctx=layer.getContext('2d');
const roster=[
 ['Miss','Overreach','He lunges past the near shoulder and turns the shield inward. Miss and he has to pull the weapons apart to get back into guard.'],
 ['Hold','Bronze vise','The disc closes on the far side as the shaft comes across the near side. Wait too long and he defaults to the forward throw.'],
 ['Forward','Shield drive','He loads his weight onto the back leg, whips the spear out of the way and punches the shield through the opponent.'],
 ['Back','Over the crest','He drops the shield below the hips and drives up through his legs. The opponent rolls over the crest and flies out behind him.']
];
const moves=['GRAB','GRAB_PULL','THROW_F','THROW_B'];
const flip=[[-1,0,0],[0,1,0],[0,0,-1]],zero=[0,0,0];
const shift=(mat,p,w=1)=>mat.map(a=>a[0]*p[0]+a[1]*p[1]+a[2]*p[2]+(a[3]||0)*w);
const plus=(a,b,k=1)=>a.map((x,i)=>x+k*b[i]);
const pos=m=>m.map(a=>a[3]);
function orient(frame,basis,base,center){
  return frame.map(m=>basis.map((b,j)=>[0,1,2,3].map(i=>b.reduce((u,x,l)=>u+x*(m[l][i]-(i===3?base[l]:0)),i===3?center[j]:0))));
}
const N=actor.v.length;
const pv=actor.v.map(([i,...v])=>[i+25,...v]);
const faces=actor.f.map(([a,b,c,col,hot,metal])=>{
  const k=actor.tint[col]||col;
  return [a+N,b+N,c+N,k,k,metal];
});
const plain=faces.filter((f,i)=>![6,12].includes(actor.v[f[0]-N][0])||['ef975e','c66239','ffbe7c'].includes(actor.f[i][3]));
const models=[plain,faces].map(tris=>({v:actor.v.concat(pv),f:actor.f.concat(tris),frames:{}}));
let current=3,variant=0,az=-80,seq=[],playing=true,i=0,frac=0,base=0,touch=null;
function timeline(m,k=0){
  const rows=[],grip=actor.grip[m===3?'THROW_B':'THROW_F'];
  const name=moves[m],late=k===1,stop=m===0?20:late?8:5;
  const start=late?7:4;
  const wait=m===1?60:late?13:6;
  const p2idle=orient(actor.frames.IDLE0,flip,zero,[0,0,464]);
  function push(s,t,phase,other,focus=null,beat=false){
    const self=actor.frames[s+t];
    rows.push({m,s,t,self,other,focus,phase,beat,frames:other?self.concat(other):self});
  }
  const still=m?p2idle:null;
  for(let t=86;t<96;t++)push('IDLE',t,'Guard',still);
  for(let t=0;t<stop;t++){
    const active=t>=4&&t<=7;
    push('GRAB',t,active?'Catch':t<4?'Reach':'Recover',still,active?shift(actor.frames['GRAB'+t][6],actor.grab.center):null,t===start);
  }
  if(m>0){
    const pull=actor.partner.PULL;
    for(let t=0;t<8+wait;t++){
      const f=pull[Math.min(t,8)],p=grip.pulled[Math.min(t,8)];
      const origin=p.center;
      const body=orient(f,p.basis,pos(f[1]),origin);
      push('GRAB_PULL',Math.min(t,8),t<8?'Pull':'Hold',body,origin,t===3||t===8);
    }
    const slot=m===1?'THROW_F':name,meta=actor.moves[slot],release=grip.release;
    for(let t=0;t<meta.n;t++){
      const flight=Math.max(0,t-release),pt=grip.path[Math.min(release,t)];
      const f=actor.partner.THROWN[Math.min(t,actor.partner.THROWN.length-1)];
      const a=actor.hits[slot][2]*Math.PI/180;
      const origin=plus(pt.center,[0,Math.sin(a)*88*flight-2*flight*flight,(m===3?-1:1)*Math.cos(a)*88*flight]);
      const body=flight>12?null:orient(f,pt.basis,pos(f[1]),origin);
      push(slot,t,flight?'Recover':t===release?'Release':t<=meta.marks.LOAD?'Load':m===3?'Lift':'Drive',body,flight?null:origin,t===release||t===meta.marks.LOAD);
    }
  }
  for(let t=0;t<12;t++)push('IDLE',t,'Guard',null);
  return rows;
}
function size(w,h){canvas.width=layer.width=w;canvas.height=layer.height=h}
function paint(rows,idx,angle,pct=0,boxes=false,gear=false){
  const W=canvas.width,H=canvas.height,r=rows[idx],m=r.m;
  const rad=angle*Math.PI/180,s=Math.sin(rad),c=Math.cos(rad);
  const scale=Math.min(W/(m===3?1750:1840),H/(m===3?1420:1130));
  const ground=H*.9,offset=(m===3?0:m===0?53:215)*s;
  const project=([x,y,z])=>[W/2+(x*c-z*s+offset)*scale,ground-y*scale];
  const grad=g.createRadialGradient(W*.5,H*.52,1,W*.5,H*.52,W*.58);
  grad.addColorStop(0,'#2d4561');grad.addColorStop(1,'#132136');
  g.fillStyle=grad;g.fillRect(0,0,W,H);
  g.fillStyle='#111f32';g.fillRect(0,ground,W,H);
  g.fillStyle='#617b97';g.fillRect(0,ground,W,1);
  function oval(p,R,y,color){
    g.beginPath();g.ellipse(...project(p),R*scale,y*scale,0,0,Math.PI*2);g.fillStyle=color;g.fill();
  }
  oval(zero,203,17,'#071023aa');
  if(r.other){
    const p=pos(r.other[1]);p[1]=0;oval(p,134,11,'#07132888');
  }
  const pulse=pct/120*(.68+.22*Math.sin(idx*.39));
  const pack=r.other?models[Number(gear)]:actor;
  pack.frames.live=r.frames;
  const data=draw(pack,{slot:'live',angle,width:W,height:H,scale,ground,offset,elevation:0,heat:pulse});
  ctx.putImageData(new ImageData(data,W,H),0,0);g.drawImage(layer,0,0);
  if(r.s.startsWith('THROW')&&r.t>=actor.grip[r.s].release&&r.t<actor.grip[r.s].release+5){
    const a=r.t-actor.grip[r.s].release;
    const [x,y]=project(shift(rows[idx-a].self[6],[9,-64,0]));
    const radius=scale*(153+14*a);
    g.save();g.translate(x,y);g.globalAlpha=1-.2*a;
    const flash=g.createRadialGradient(0,0,0,0,0,radius);
    flash.addColorStop(0,'#fffde4');flash.addColorStop(.28,'#ffca6988');flash.addColorStop(1,'#ffb53800');
    g.fillStyle=flash;g.fillRect(-radius,-radius,radius*2,radius*2);
    for(let j=0;j<9;j++){
      g.rotate(Math.PI*2/9);g.fillStyle='#ffedbe';
      g.beginPath();g.moveTo(radius*.15,-2);g.lineTo(radius*(j%2?.99:.72),0);g.lineTo(radius*.15,2);g.fill();
    }
    g.restore();
  }
  if(boxes&&r.focus){
    const on=r.phase==='Catch';
    const [x,y]=project(r.focus);
    g.strokeStyle='#ffe196';g.fillStyle='#ffca5830';g.lineWidth=2;
    g.beginPath();g.arc(x,y,on?actor.grab.radius*scale/1.05:6,0,Math.PI*2);g.fill();g.stroke();
    if(!on){
      const q=project(shift(r.self[6],[9,-64,0]));
      g.beginPath();g.moveTo(...q);g.lineTo(x,y);g.stroke();
    }
  }
}
function render(){
 if(!seq.length)return;
 const r=seq[i],pct=+$('#damage').value;
 const name=current===3?'THROW_B':'THROW_F';
 const value=actor.hits[name][1],hit=value+Math.ceil(value*pct/400);
 paint(seq,i,az,pct,$('#boxes').checked,$('#gear').checked);
 scrub.value=i;
 $('#counter').textContent=(i+1)+' / '+seq.length;
 $('#reading').textContent=r.phase+' · '+r.t;
 $('#score').textContent=r.phase==='Release'?hit+'%':r.phase==='Hold'?'Locked':r.phase==='Catch'?'Active':'';
 $('#pct').textContent=pct+'%';
 $('#window').textContent=current===0?'Active on ticks 4–7':(current===1?'Auto · ':current===2?'Drive · ':'Toss · ')+hit+'%   /   '+actor.hits[name][2]+'°';
 $('#note').textContent=current===0?'20 ticks to recover on a miss.':current===1?'The native hold lasts up to 60 ticks. Press A for forward, or flick the stick to choose a direction.':'Release on tick '+actor.grip[name].release+'   ·   '+actor.moves[name].n+' ticks from throw input to guard';
 $('#description').textContent=roster[current][2];
}
function mark(group,k){group.forEach((b,n)=>b.setAttribute('aria-pressed',n===k))}
const tabs=roster.map(([text],m)=>{
 const b=document.createElement('button');b.textContent=text;
 b.onclick=()=>choose(m);$('nav').appendChild(b);return b;
});

function choose(m,k=variant){
 current=m;variant=k;mark(tabs,m);
 $('#title').textContent=roster[m][1];
 const list=$('#variants');list.replaceChildren();
 (m===0?[]:['Early catch','Late catch']).forEach((text,j)=>{
   const b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',k===j);
   b.onclick=()=>choose(current,j);list.appendChild(b);
 });
 seq=timeline(m,k);
 const rail=$('#rail');rail.replaceChildren();
 for(const r of seq){
   const div=document.createElement('span');div.style.background=r.phase==='Release'||r.phase==='Catch'?'#ffcd78':r.phase==='Hold'?'#8cc9ee':r.focus?'#7b6e59':'#364961';
   rail.appendChild(div);
 }
 i=playing?0:seq.findIndex(r=>r.phase===(m===0?'Catch':m===1?'Hold':'Release'));
 frac=0;scrub.max=seq.length-1;render();
}
$('#impact').onclick=()=>{
 const a=seq.findIndex((r,n)=>n>i&&r.beat);
 seek(a<0?seq.findIndex(r=>r.beat):a)
};
function angle(a){
 az=a;
 for(const el of document.querySelectorAll('[data-a]'))el.setAttribute('aria-pressed',Number(el.dataset.a)===a);
 render();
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
$('#gear').onchange=$('#boxes').onchange=render;$('#damage').oninput=render;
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
resize();choose(3);angle(-80);window.onresize=resize;run(true);requestAnimationFrame(animate);
