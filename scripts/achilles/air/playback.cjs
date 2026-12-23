/* UI and projection tests on the generated local review page. --film writes preview frames. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/air');
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const p=await browser.newPage({viewport:{width:1100,height:890}}),errors=[];
   p.on('pageerror',e=>errors.push(e.stack));
   await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);

   await p.evaluate(()=>seek(18));
   await p.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await p.locator('#boxes').check();
   await p.locator('#damage').fill('120');
   assert.match(await p.locator('#score').innerText(),/16%/);
   await p.locator('nav button').nth(1).click();
   assert.match(await p.locator('#score').innerText(),/4%/);
   await p.locator('#impact').click();
   assert.match(await p.locator('#score').innerText(),/15%/);
   await p.locator('#next').click();
   assert.equal(await p.locator('#scrub').inputValue(),'20');
   await p.locator('#prev').click();
   await p.setViewportSize({width:375,height:850});
   await p.locator('nav button').last().click();
   await p.locator('#variants button').nth(1).click();
   await p.locator('#angles button').last().click();
   assert.match(await p.locator('#score').innerText(),/21%/);
   await p.screenshot({path:path.join(dir,'mobile.png'),fullPage:true});
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375);
   console.log(await p.evaluate(()=>{
     const results=[];
     for(let m=0;m<5;m++)for(let k=0;k<3;k++){
       choose(m,k);
       let top=1,left=1,bottom=1;
       const W=417,H=320,cam=camera(W,H,m,-90);
       for(const r of seq){
         const offset=cam.view(r),frame=actor.frames[r.key];
         if(!frame)throw Error(r.key);
         for(const [j,x,y,z] of actor.v){
           const [a,b,c]=frame[j];
           const X=a[0]*x+a[1]*y+a[2]*z+a[3],Y=b[0]*x+b[1]*y+b[2]*z+b[3],Z=c[0]*x+c[1]*y+c[2]*z+c[3];
           left=Math.min(left,.5-Math.hypot(X,Z+offset)*cam.scale/W);
           const yScreen=(cam.origin(r)-Y*cam.scale)/H;
           top=Math.min(top,yScreen);bottom=Math.min(bottom,1-yScreen);
         }
       }
       results.push([m,k,seq.length,Math.round(left*W),Math.round(top*H),Math.round(bottom*H)]);
       seek(seq.findIndex(r=>r.boxes.length));
       if(!$('#score').textContent.includes('%'))throw new Error('No contact');
     }
     return results;
   }));
   assert.deepEqual(errors,[]);
   if(process.argv.includes('--play')){
     console.log(await p.evaluate(async()=>{
       const passed=[];
       $('#speed').value='1';
       $('#boxes').checked=false;
       $('#damage').value=0;
       for(let m=0;m<5;m++)for(let k=0;k<3;k++){
         angle(-90);choose(m,k);seek(0);run(true);
         const start=performance.now(),reps=k===0?2:1;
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
   run(false);
   window.onresize=null;
   const W=226,H=203;
   size(2*W,2*H);
   const board=document.createElement('canvas'),b=board.getContext('2d');
   board.width=5*W+12;board.height=35+H;
   b.imageSmoothingQuality='high';
   const takes=roster.map((_,m)=>[timeline(m,0),timeline(m,1)]);
   window.shoot=t=>{
     b.fillStyle='#0c1524';b.fillRect(0,0,board.width,board.height);
     b.font='18px Cambria';b.textAlign='center';
     takes.forEach((take,m)=>{
       const x=m*(W+3),k=t>=112?1:0,rows=take[k];
       const q=k?t-112:t-14*m,angle=[-79,-72,-80,-82,-71][m];
       const r=rows[q];
       if(r)paint(rows,q,angle,0,false,true);
       else if(k)paint(rows,rows.length-1,angle,0,false,true);
       else {
         const f=(14+q+192-(q<0?0:rows.length))%24;
         paint([{...rows[0],key:'FALL_AERIAL'+f,t:f}],0,angle,0,false,true);
       }
       b.drawImage(canvas,x,35,W,H);
       b.fillStyle=r?.boxes.length?'#ffd184':'#fff2d5';
       b.fillText(['Neutral air','Forward air','Back air','Up air','Down air'][m],x+W/2,23);
       if(r?.boxes.length)b.fillRect(x,32,W,3);
     });
     return board.toDataURL().split(',')[1];
   };
 });
 for(let t=0;t<168;t++)write('film/'+t+'.png',await p.evaluate(t=>window.shoot(t),t));
 for(let m=0;m<5;m++)for(let k=0;k<2;k++){
   const data=await p.evaluate(([m,k])=>{
     const rows=timeline(m,k),board=document.createElement('canvas'),b=board.getContext('2d');
     size(300,220);board.width=8*152;board.height=112*Math.ceil(rows.length/8);
     b.fillStyle='#0c1524';b.fillRect(0,0,board.width,board.height);
     for(let t=0;t<rows.length;t++){
       paint(rows,t,k?65:-82,0,false,true);
       const x=t%8*152,y=Math.floor(t/8)*112;
       b.drawImage(canvas,x,y,150,110);
       b.fillStyle='#ffd184';
       if(rows[t].boxes.length)b.fillRect(x,y,150,2);
       b.fillText(t,x+4,y+12);
     }
     return board.toDataURL().split(',')[1];
   },[m,k]);
   write('trace-'+m+'-'+k+'.png',data);
 }
}
