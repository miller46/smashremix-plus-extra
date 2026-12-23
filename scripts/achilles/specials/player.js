const $=s=>document.querySelector(s);
const canvas=$('canvas'),g=canvas.getContext('2d'),layer=document.createElement('canvas'),ctx=layer.getContext('2d');
const tabs=[...document.querySelectorAll('nav button')],play=$('#play'),scrub=$('#scrub');
const options=[['Tap','Partial','Full charge'],['Shield bash','Reflect & riposte'],['Hold back','Neutral','Hold forward']];
let current=0,variant=2,air=false,az=-70,i=0,seq=[],playing=true,base=0,frac=0,touch=null;
const hits=(base,pct)=>base+Math.ceil(base*Math.min(pct,120)/400);
const labels={IDLE:'Guard',FALL_AERIAL:'Descent',FALL_SPECIAL:'Exposed',LANDING_SPECIAL:'Landing',
 SPEAR_WIND:'Draw',SPEAR_HOLD:'Charge',SPEAR_RELEASE:'Quick thrust',SPEAR_DRIVE:'Long step',
 SPEAR_FURY:'Full lunge',SHIELD:'Shield bash',SHIELD_REACT:'Riposte',USP:'Ascent'};
function timeline(move,choice,high){
 const rows=[],ga=high?'_AIR':'_GROUND',rest=high?'FALL_AERIAL':'IDLE';
 let z=0,y=0,contact=-1;
 function add(name,n,start=0,travel=null){
   const slot=labels[name]&&record.events[name+ga]?name+ga:name;
   const ev=record.events[slot]||{damage:[],cues:[]};
   for(let f=0;f<n;f++){
     const t=f+start;
     if(travel)[z,y]=travel(f,t);
     const damage=ev.damage.find(d=>d[0]===t)?.[1]||0;
     const active=name==='SHIELD'&&t>=2&&t<13||name==='SHIELD_REACT'&&t<4;
     let phase=labels[name];
     if(name==='USP')phase=t<4?'Load':t<8?'Shield lift':t<15?'Rising point':'Release';
     if(active&&name==='SHIELD'&&!damage)phase='Reflect';
     rows.push({slot,t,key:slot+t,z,y,damage,active,phase,cues:ev.cues.filter(c=>c[0]===t&&c[1]==='GFX'),
                shield:name==='SHIELD'||name==='USP'&&t<7});
   }
 }
 add(rest,12,high?12:84);
 if(move===0){
   add('SPEAR_WIND',5);
   const charge=[0,14,25][choice];
   for(let tick=0;tick<charge;tick++){
     add('SPEAR_HOLD',1,tick%12);
     if(tick>=12)rows.at(-1).cues=[];
     rows.at(-1).phase='Charge '+(tick+1)+'/25';
   }
   add(['SPEAR_RELEASE','SPEAR_DRIVE','SPEAR_FURY'][choice],[19,23,28][choice],0,t=>
     [high?0:[24,56,96][choice]*(Math.min(5,t)+Math.min(2,Math.max(0,t-5))*.5),0]);
 }else if(move===1){
   if(choice){
     add('SHIELD',7);
     contact=rows.length;
     add('SHIELD_REACT',21,0,t=>[high?0:48*(Math.min(5,t)+Math.min(2,Math.max(0,t-5))*.5),0]);
   }else add('SHIELD',25);
 }else{
   const positions=flight[['vertical','normal','long'][choice]];
   add('USP',38,0,t=>t?positions[t-1]:[0,0]);
   const endZ=z,endY=y;
   add('FALL_SPECIAL',18,0,t=>[endZ,endY*(1-t/18)]);
   z=endZ;y=0;
   add('LANDING_SPECIAL',24);
 }
 add(move===2?'IDLE':rest,22);
 // Ease the tracking camera back to the start during the guard at the loop seam.
 for(let n=0;n<22;n++)rows[rows.length-22+n].pan=(1+Math.cos(Math.PI*n/21))*.5;
 rows.contact=contact;
 return rows;
}
function camera(w,h,move,choice,high,angle){
 const rise=move===2;
 const height=rise?1610:high?1060:995;
 const width=rise?1640:move===0&&!high?1730:1590;
 const scale=Math.min(w/width,h/height);
 const ground=Math.min(h*.912,(h+height*scale*.82)/2);
 const rad=angle*Math.PI/180,c=Math.cos(rad),s=Math.sin(rad);
 const center=rise?90:move===0&&!high?Math.round(191+[144,336,576][choice]*.22):177;
 function view(row){
   const dy=rise?row.y*.27:0;
   return {ground:ground-dy*scale,offset:-s*(row.z*(row.pan??1)*(rise?.21:.43)-center)};
 }
 function world(row,j,xyz){
   const b=actor.frames[row.key][j];
   const [x,y,z]=b.map(v=>v[0]*xyz[0]+v[1]*xyz[1]+v[2]*xyz[2]+v[3]),v=view(row);
   return [w/2+(x*c-z*s+v.offset)*scale,v.ground-y*scale];
 }
 return {view,world,scale,ground,s,c};
}
function paint(rows,idx,a,move,choice,high,pct,boxes,film=false){
 const W=canvas.width,H=canvas.height,row=rows[idx];
 const {view,world,scale,ground,s,c}=camera(W,H,move,choice,high,a);
 const v=view(row),ox=W/2+v.offset*scale;
 const tag=rows.contact;
 g.clearRect(0,0,W,H);
 const grad=g.createRadialGradient(W*.51,H*.50,15,W*.5,H*.5,Math.max(W*.58,H*.72));
 grad.addColorStop(0,'#2b4260');grad.addColorStop(1,'#152237');g.fillStyle=grad;g.fillRect(0,0,W,H);
 if(!high||move===2){
   g.fillStyle='#111f32';g.fillRect(0,ground,W,H-ground);g.fillStyle='#71839b';g.fillRect(0,ground,W,1);
   g.fillStyle='#3a4b62';
   for(let x=ox+row.z*s*scale*2%80-80*Math.ceil(W/80);x<W;x+=80)g.fillRect(x,ground,1,4);
   g.fillStyle='#09132277';g.beginPath();g.ellipse(ox,ground,262*scale*(1-.45*row.y/1200),15*scale,0,0,Math.PI*2);g.fill();
 }
 const feature=(r,j=16)=>world(r,j-4,j===16?[0,-436,0]:[9,-64,0]);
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
 if(tag>0&&Math.abs(idx-tag)<15){
   const elapsed=idx-tag,point=feature(rows[tag-1],10);
   const x=point[0]+Math.abs(elapsed)*scale*(-s)*92,y=point[1]-Math.max(0,elapsed)*scale*20;
   const tint=elapsed<0?'#86dfff':'#ffbb55';
   g.strokeStyle=tint+'bb';g.lineWidth=5*scale;
   g.beginPath();g.moveTo(x,y);g.lineTo(x-s*scale*(elapsed<0?150:-138),y+(elapsed<0?0:29*scale));g.stroke();
   spark(x,y,58*scale,tint);
 }
 const data=draw(actor,{slot:row.key,angle:a,width:W,height:H,ground:v.ground,scale,offset:v.offset,elevation:0});
 if(pct){
   const rate=pct<40?4:pct<85?2:1,step=Math.floor(idx/rate)%16;
   const alpha=Math.round((89+43*(.5-.5*Math.cos(2*Math.PI*step/16)))*pct/120)/255;
   for(let j=0;j<data.length;j+=4)if(data[j+3]){
      data[j]+=alpha*(245-data[j]);data[j+1]+=alpha*(28-data[j+1]);data[j+2]+=alpha*(10-data[j+2]);
   }
 }
 ctx.putImageData(new ImageData(data,W,H),0,0);g.drawImage(layer,0,0);
 if(row.damage&&!row.shield){
   const trail=rows.slice(Math.max(0,idx-3),idx+1).map(r=>feature(r));
   g.save();g.lineCap='round';
   for(let j=1;j<trail.length;j++){
     g.beginPath();g.moveTo(...trail[j-1]);g.lineTo(...trail[j]);g.strokeStyle=['#ffcb730e','#ffcb7320','#ffdc8d61'][j-1];g.lineWidth=(2+j*3)*scale;g.stroke();
   }
   g.restore();
 }
 for(let k=0;k<7&&idx>=k;k++)for(const ev of rows[idx-k].cues){
   const [,_,id,bone]=ev;
   if(id===31&&k<5){
     const point=feature(row,bone);
     spark(...point,scale*(90-17*k),bone===16?'#b9e6ff':'#ffbb5d');
   }else if(id===18){
     const anchor=W/2+view(rows[idx-k]).offset*scale;
     g.fillStyle='rgba(193,210,234,'+(.19-.025*k)+')';
     for(let n=0;n<6;n++){
       g.beginPath();g.ellipse(anchor+s*(65+23*n+16*k)*scale,ground-(13+5*k+11*Math.cos(n))*scale,
           (13+5*k)*scale,(8+3*k)*scale,0,0,Math.PI*2);g.fill();
     }
   }
 }
 if(boxes){
   if(row.active)ring(...world(row,6,[9,-32,0]),147*1.05*scale,'#79e4fb','#67f4ff2a');
   if(row.damage){
     if(row.shield)ring(...world(row,6,[9,-32,0]),155*scale,'#ffd585','#ffd58536');
     else for(let [y,r] of [[-413,66],[-252,123],[-26,123],[201,123]])
       ring(...world(row,12,[0,y,0]),r*scale,'#ffad81','#ff743638');
   }
 }
 if(film)return;
 $('#reading').textContent=row.phase+'  ·  '+row.t;
 $('#score').textContent=[row.active?'Reflecting':'',row.damage?hits(row.damage,pct)+'% '+(row.shield?'rim':'tip'):''].filter(Boolean).join('  /  ');
 $('#pct').value=pct+'%';
 $('#counter').value=(idx+1)+' / '+rows.length;
 scrub.value=idx;
}
function render(){
 if(!seq.length)return;
 const pct=Number($('#damage').value);
 paint(seq,i,az,current,variant,air,pct,$('#boxes').checked);
 const hit=b=>hits(b,pct)+'%';
 $('#description').textContent=[
   'Tap B for a quick thrust. Hold through the chime for a longer step or let it fire at full charge. '+(air?'In the air the point angles down. Only the full-charge tip spikes. ':'')+'Tip damage is '+hit([10,16,23][variant])+'.',
   'The shield swats nearby fighters upward for '+hit(6)+' and reflects from ticks 2–12. A successful return triggers one automatic riposte for up to '+hit(15)+'.',
   'The rising shield can catch for '+hit(4)+' before the spear hits for up to '+hit(13)+'. '+['Hold back for the highest rise and backward drift.','Release the stick for a diagonal lift.','Hold forward to cover more ground at a lower angle.'][variant]+' He is exposed on the way down.'
 ][current];
}
function mark(group,k){group.forEach((b,n)=>b.setAttribute('aria-pressed',n===k))}
function choose(m,k,h){
 current=m;variant=k;air=h;
 mark(tabs,m);mark([...document.querySelectorAll('#terrain button')],Number(h));
 const list=$('#variants');list.replaceChildren();
 options[m].forEach((text,j)=>{
   const b=document.createElement('button');b.textContent=text;b.setAttribute('aria-pressed',k===j);
   b.onclick=()=>choose(current,j,air);list.appendChild(b);
 });
 seq=timeline(m,k,h);i=0;frac=0;scrub.max=seq.length-1;render();
}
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
tabs.forEach((b,j)=>b.onclick=()=>choose(j,j?1:2,air));
document.querySelectorAll('#terrain button').forEach((b,k)=>b.onclick=()=>choose(current,variant,!!k));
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
resize();choose(0,2,false);angle(-61);window.onresize=resize;run(true);requestAnimationFrame(animate);
