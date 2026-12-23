/* UI and projection tests on the generated local review page. --film writes preview frames. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/ground');
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const p=await browser.newPage({viewport:{width:1100,height:890}}),errors=[];
   p.on('pageerror',e=>errors.push(e.stack));
   await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);

   await p.evaluate(()=>{run(false);choose(5);});
   await p.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await p.locator('#boxes').check();
   await p.locator('#damage').fill('120');
   assert.match(await p.locator('#score').innerText(),/25%/);
   await p.locator('#charged').check();
   assert.match(await p.locator('#score').innerText(),/36%/);
   await p.locator('#charged').uncheck();
   await p.setViewportSize({width:375,height:850});
   await p.locator('#variants button').first().click();
   await p.locator('#angles button').last().click();
   await p.screenshot({path:path.join(dir,'mobile.png'),fullPage:true});
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375);
   await p.locator('nav button').last().click();
   await p.locator('#impact').click();
   assert.match(await p.locator('#score').innerText(),/20%/);
   await p.locator('#next').click();
   assert.equal(await p.locator('#scrub').inputValue(),'29');
   await p.locator('#prev').click();
   const results=await p.evaluate(()=>{
     const results=[];
     for(let m=0;m<8;m++)for(let k=0;k<Math.max(1,options(m).length);k++){
       choose(m,k);
       let top=1,left=1;
       const W=417,H=398,cam=camera(W,H,m,-90);
       for(const r of seq){
         const offset=cam.view(r),frame=actor.frames[r.key];
         if(!frame)throw Error(r.key);
         for(const [j,x,y,z] of actor.v){
           const [a,b,c]=frame[j];
           const X=a[0]*x+a[1]*y+a[2]*z+a[3],Y=b[0]*x+b[1]*y+b[2]*z+b[3],Z=c[0]*x+c[1]*y+c[2]*z+c[3];
           left=Math.min(left,.5-Math.hypot(X,Z+offset)*cam.scale/W);
           top=Math.min(top,(cam.ground-Y*cam.scale)/H);
         }
       }
       results.push([m,k,seq.length,Math.round(left*W),Math.round(top*H)]);
       seek(seq.findIndex(r=>r.boxes.length));
       if(!$('#score').textContent.includes('%'))throw new Error('No contact');
     }
     return results;
   });
   console.log(results);
   assert.deepEqual(errors,[]);
   if(process.argv.includes('--play')){
     console.log(await p.evaluate(async()=>{
       const passed=[];
       $('#speed').value='1';
       $('#boxes').checked=false;
       $('#damage').value=0;
       for(let m=0;m<8;m++)for(let k=0;k<Math.max(1,options(m).length);k++){
         angle(-90);choose(m,k);seek(0);run(true);
         const start=performance.now(),reps=k===defaults[m]?2:1;
         let loops=0,prev=0;
         while(loops<reps){
           await new Promise(resolve=>requestAnimationFrame(resolve));
           if(prev>i)loops++;
           prev=i;
           if(performance.now()-start>6000)throw Error('Playback stalled');
         }
         run(false);
         passed.push([m,k,loops,Math.round(performance.now()-start)]);
       }
       return passed;
     }));
   }
   if(process.argv.includes('--film'))await film(p);
   assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

async function film(p){
  fs.mkdirSync(path.join(dir,'film'),{recursive:true});
  await p.evaluate(()=>{
    run(false);window.onresize=null;
    const W=249,H=176;
    size(W*2,H*2);
    const board=document.createElement('canvas');
    board.width=4*W+9;board.height=2*(H+34);
    const b=board.getContext('2d');
    b.imageSmoothingQuality='high';
    const order=[0,1,2,3,4,5,6,7],start=[0,13,32,49,67,84,104,124];
    const titles=['Jab combo','Dash attack','Forward tilt','Up tilt','Down tilt','Forward smash','Up smash','Down smash'];
    const takes=order.map(m=>timeline(m,defaults[m]));
    b.fillStyle='#0c1524';b.fillRect(0,0,board.width,board.height);
    b.textBaseline='middle';b.font='bold 18px Cambria';b.fillStyle='#fff1d6';
    titles.forEach((name,m)=>b.fillText(name,(W+3)*(m%4)+12,Math.floor(m/4)*(H+34)+16));
    window.shoot=t=>{
      for(const m of order){
        const rows=takes[m],q=t-start[m],x=(W+3)*(m%4),y=Math.floor(m/4)*(H+34);
        const a=[-67,-58,-86,68,-76,-81,-80,-83][m];
        let active=false;
        if(q<0||q>=rows.length){
          const n=q<0?q+84:q-rows.length+19;
          const frame={...rows[0],key:'IDLE'+((n+192)%96),z:m===1?record.travel.at(-1):0};
          paint([frame],0,a,0,false,true);
        }else{
          paint(rows,q,a,0,false,true);
          active=!!rows[q].boxes.length;
        }
        b.drawImage(canvas,x,y+34,W,H);
        b.fillStyle=active?'#ffc56d':'#30475f';b.fillRect(x,y+32,W,2);
      }
      return board.toDataURL().split(',')[1];
    };
  });
  for(let t=0;t<180;t++)write('film/'+t+'.png',await p.evaluate(k=>window.shoot(k),t));
  for(const m of [0,1,2,3,4,5,6,7]){
    const rows=await p.evaluate(m=>{
      const board=document.createElement('canvas'),b=board.getContext('2d');
      const variants=options(m)===aim?[0,2,4]:[defaults[m]];
      const n=m===1?49:m===7?42:35;
      board.width=7*167;board.height=variants.length*Math.ceil(n/7)*112;
      size(330,218);
      for(const [j,k] of variants.entries()){
        const rows=timeline(m,k);
        for(let p=0;p<n;p++){
          const tick=(m===1?6:9)+p;
          const x=p%7*167,y=(j*Math.ceil(n/7)+Math.floor(p/7))*112;
          paint(rows,tick,j===1?69:-81,0,false,true);
          b.drawImage(canvas,x,y,165,109);
          b.fillStyle=rows[tick].boxes.length?'#ffcd72':'#122133';b.fillRect(x,y+109,165,2);
        }
      }
      return board.toDataURL().split(',')[1];
    },m);
    write('trace-'+m+'.png',rows);
  }
}
