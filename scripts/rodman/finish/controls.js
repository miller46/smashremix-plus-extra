const el=id=>document.getElementById(id), A=pack.actors, clips=A[1].clips, choice=el('choice');
const drawCourt=study(pack), frames=['left','right'].map(id=>{
  let c=el(id).getContext('2d');return {c,im:c.createImageData(pack.width,pack.height)}
});
const sets=[
 ['Highlights',['DASH_ATTACK','RUN','USMASH','FAIR','THROW_B','TAUNT','MENU_VICTORY_2','DUNK_AIR','ARC']],
 ['Ball',['PASS_GROUND','PASS_AIR','DUNK_GROUND','BOXOUT_GROUND','BOXOUT_AIR','FALL_SPECIAL','LANDING_SPECIAL']],
 ['Movement',Object.keys(clips).filter(k=>/^(IDLE|WALK|CROUCH|TURN|DASH$|RUN_|JUMP|AIR_JUMP|FALL$|FALL_AERIAL|LANDING_(LIGHT|HEAVY))/.test(k))],
 ['Attack',['JAB_1','JAB_2','JAB_3','FTILT_HIGH','FTILT','FTILT_LOW','UTILT','DTILT','FSMASH','DSMASH','NAIR','BAIR','UAIR','DAIR','GRAB','GRAB_PULL','THROW_F']],
 ['Air landings',Object.keys(clips).filter(k=>/^LANDING_.AIR$/.test(k))],
 ['Arena',['MENU_WAIT','MENU_SELECTED','ENTRY_START','ENTRY_END','MENU_VICTORY_1','MENU_VICTORY_3','MENU_LOSE']],
 ['Reactions',Object.keys(clips).filter(k=>/^(TEETER|CLIFF|HURT)/.test(k))]
];
const seen=new Set(), aliases={ARC:'Missed dunk • rebound test',FAIR:'Forward air • swat',BAIR:'Back air • denial',DAIR:'Down air • stomp',UAIR:'Up air • tip',NAIR:'Neutral air • clear space',DASH_ATTACK:'Dash attack • shoulder drive',USMASH:'Up smash • rebound',THROW_B:'Back throw • around the hip',TAUNT:'Taunt • louder',MENU_VICTORY_2:'Victory • check the hair'};
if(pack.phase===6){
 const focus=['BOXOUT_GROUND','BOXOUT_AIR','JAB_1','JAB_2','JAB_3','JUMP_F','FALL','FALL_AERIAL','FALL_SPECIAL','LANDING_SPECIAL','PASS_GROUND','DUNK_AIR'];
 for(const group of sets)group[1]=group[1].filter(k=>!focus.includes(k));
 sets[0][0]='Highlights';
 sets.unshift(['New this build',focus]);
 Object.assign(aliases,{BOXOUT_GROUND:'Down B • Floor slam',BOXOUT_AIR:'Air Down B • Dive',JAB_1:'Jab 1 • Strip',JAB_2:'Jab 2 • Cross',JAB_3:'Jab 3 • Shove',FALL:'After jump',FALL_AERIAL:'After double jump',FALL_SPECIAL:'After Up B',LANDING_SPECIAL:'Dunk landing',PASS_GROUND:'Neutral B • Pass',DUNK_AIR:'Up B • Dunk'});
}
for(const [name,keys] of sets){
 const group=document.createElement('optgroup');group.label=name;
 for(const key of keys){
  if(key!=='ARC'&&!clips[key]) throw Error(key);
  seen.add(key);
  const label=key.replaceAll('_',' ').toLowerCase();
  group.append(new Option(aliases[key]||label[0].toUpperCase()+label.slice(1),key));
 }
 choice.append(group)
}
for(const k of Object.keys(clips))if(!seen.has(k))choice.add(new Option(k,k));
const colors=['#40ee46','#ff4035','#537cff','#f8d337','#ff5aee','#e4e6ec'];
const tiles=pack.palettes.map(atlas=>atlas.map(tile=>({...tile,rgb:Uint8Array.from(atob(tile.rgb),c=>c.charCodeAt(0))})));
const recolored=tiles[1].flatMap((v,i)=>pack.palettes[0][i].rgb===pack.palettes[1][i].rgb?[]:[i]);
let key,t=0,n,playing=true,last=0,elapsed=0,color=0;
colors.forEach((hex,i)=>{
 let b=document.createElement('button');b.style.background=hex;b.title=pack.colors[i];
 b.setAttribute('aria-label',b.title);el('swatches').append(b);
 b.onclick=()=>{color=i;show()}
});
const paired={GRAB_PULL:[0,15],THROW_F:[15,17],THROW_B:[32,19]};
function plot(ctx,time){
 const {points,touches}=pack.arc;
 ctx.fillStyle='#161f2d';ctx.fillRect(0,0,440,404);
 const xy=([x,y])=>[32+x*.55,346-y*.182];
 ctx.beginPath();ctx.strokeStyle='#8492a4';ctx.moveTo(0,346);ctx.lineTo(440,346);ctx.stroke();
 points.forEach((q,i)=>{
   const [x,y]=xy(q);ctx.fillStyle=q[2]===12?'#ff9d49':'#b9f562';ctx.globalAlpha=i<=time?1:.21;
   ctx.beginPath();ctx.arc(x,y,i===time?Math.round((pack.arc.clearance||42)*.182):1.8,0,Math.PI*2);ctx.fill();
 });
 ctx.globalAlpha=1;ctx.fillStyle='white';ctx.font='bold 18px system-ui';
 ctx.fillText(time>=touches[1]?'Second touch  /  removed':time>=touches[0]?'Live rebound  /  4%':'Downward shot  /  12%',128,64)
}
function show(){
 const arc=key==='ARC',pair=paired[key],angle=Number(el('angle').value);
 pack.scale=el('far').checked ? .131 : pair ? .31 : .392;
 const active=arc?'DUNK_AIR':key, prior=A[0].clips[active];
 for(let side=0;side<2;side++){
  const {c,im}=frames[side];
  if(arc&&side){plot(c,t);continue}
  let id=side,k=active,at=arc?20:t,view=angle;
  if(!side&&!prior){id=1;view=angle-88}
  if(!side&&prior&&!arc)at=Math.min(prior.n-1,Math.round(t*(prior.n-1)/(n-1)));
  if(pair&&side){
    id=4;k='pair';at=(pair[0]+t)*2;view=angle+64
  }else{
    const end=k.startsWith('DUNK')?20:k.startsWith('PASS')?12:k.startsWith('BOXOUT')?(side&&pack.phase===6?19:30):0;
    if(at>=2&&at<end)id+=2;
    if(side||!prior) for(const i of recolored) A[id].mesh.atlas[i]=tiles[color][i]
  }
  drawCourt(id,k,at,view,im.data);c.putImageData(im,0,0);
  el(side?'rt':'lt').textContent=pair&&side?'RELEASE STUDY':side?pack.colors[color].toUpperCase():'T '+at
 }
 if(arc)el('rt').textContent='FLAT FLOOR';
 el('before').textContent=arc?'RELEASE':prior?pack.control+'  /  MATCHED PHASE':pack.version+'  /  SECOND ANGLE';
 el('tick').textContent=t+' / '+(n-1);el('scrub').value=t;
 [...el('swatches').children].forEach((b,i)=>b.classList.toggle('chosen',i===color));
}
function select(){
 key=choice.value;
 const pair=paired[key],arc=key==='ARC';
 n=arc?pack.arc.points.length:pair?pair[1]:clips[key].n;
 t=0;elapsed=0;el('scrub').max=n-1;
 el('angle').value=/^MENU|TAUNT|ENTRY/.test(key)?'-15':'-64';
 const hint=pack.phase===6?({
  BOXOUT_GROUND:'Down B   /   13%   /   One floor hit on either side',
  BOXOUT_AIR:'Air Down B   /   13%   /   Dive from tick 10. The ball spikes on the way down.',
  JAB_1:'A   /   3%   /   Tap A again during recovery',
  JAB_2:'A · A   /   3%   /   Tap A again to shove',
  JAB_3:'A · A · A   /   6%   /   Rising finish',
  DUNK_GROUND:'Up B   /   12%   /   A missed dunk can rebound once for 4%',
  DUNK_AIR:'Up B   /   12%   /   A missed dunk can rebound once for 4%'
 })[key]:null;
 const labels=Object.entries(pack.markers[key]||{}).map(([k,v])=>k.replaceAll('_',' ').toLowerCase()+' '+v);
 el('desc').textContent=arc?'One weak bounce on the first floor touch. The second touch ends the shot.':
 pair?'Second Rodman in red. The camera turns with the paired actors. The study ends at the release or the hold.':
 (hint?hint+'   •   ':'')+(labels.join('   •   ')||choice.selectedOptions[0].text)+'    /    '+(clips[key].loop?'Loop':'Single action')+'    /    60 Hz';
 show()
}
function play(x){playing=x;el('pause').textContent=x?'Pause':'Play'}
function next(i){choice.selectedIndex=(choice.selectedIndex+choice.length+i)%choice.length;select()}
el('prev').onclick=()=>next(-1);el('next').onclick=()=>next(1);
choice.onchange=select;el('angle').onchange=el('far').onchange=show;
el('pause').onclick=()=>play(!playing);
el('scrub').oninput=()=>{play(false);t=+el('scrub').value;show()};
document.onkeydown=e=>{
 if(['SELECT','INPUT','BUTTON'].includes(e.target.tagName))return;
 if(e.code==='Space'){e.preventDefault();play(!playing)}
 if(e.key.startsWith('Arrow')){e.preventDefault();play(false);t=(t+n+(e.key==='ArrowRight'?1:-1))%n;show()}
};
document.querySelectorAll('[data-audio]').forEach(b=>b.onclick=()=>new Audio(b.dataset.audio+'.wav').play());
function frame(now){
 if(last&&playing){
  elapsed+=Math.min(150,now-last)*.06*Number(el('rate').value);
  if(elapsed>=1){t=(t+Math.floor(elapsed))%n;elapsed%=1;show()}
 }
 last=now;requestAnimationFrame(frame)
}
select();requestAnimationFrame(frame);
