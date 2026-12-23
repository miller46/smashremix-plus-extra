/* UI and projection tests on the generated local review page. --film writes preview frames. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/throws');
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const p=await browser.newPage({viewport:{width:1100,height:890}}),errors=[];
   p.on('pageerror',e=>errors.push(e.stack));
   await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);


   await p.evaluate(()=>{run(false);choose(3,0)});
   await p.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await p.locator('#damage').fill('120');
   assert.match(await p.locator('#score').innerText(),/19%/);
   await p.locator('#boxes').check();
   await p.locator('#gear').check();
   await p.locator('#variants button').last().click();
   await p.locator('#next').click();
   await p.locator('#prev').click();
   assert.match(await p.locator('#score').innerText(),/19%/);
   await p.setViewportSize({width:375,height:840});
   await p.locator('nav button').nth(2).click();
   assert.match(await p.locator('#score').innerText(),/15%/);
   await p.locator('#angles button').last().click();
   await p.screenshot({path:path.join(dir,'mobile.png'),fullPage:true});
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375);
   await p.locator('#impact').click();
   assert.match(await p.locator('#score').innerText(),/active/i);
   if(process.argv.includes('--play'))console.log(await p.evaluate(async()=>{
     const results=[];
     $('#damage').value=0;$('#speed').value='1';
     $('#boxes').checked=false;
     for(let m=0;m<4;m++)for(let k=0;k<(m?2:1);k++){
       $('#gear').checked=!!k;
       angle(k?65:-90);choose(m,k);seek(0);run(true);
       const start=performance.now();let n=0,last=0;
       while(n<2){
         await new Promise(resolve=>requestAnimationFrame(resolve));
         if(i<last)n++;
         if(performance.now()-start>10000)throw Error('Playback stalled');
         last=i;
       }
       run(false);results.push([m,k,n,seq.length,Math.round(performance.now()-start)]);
     }
     return results;
   }));
   await p.evaluate(()=>{run(false);window.onresize=null});
   if(process.argv.includes('--film'))await film(p);
   if(process.argv.includes('--review'))for(const m of [3,2,1,0]){
     const shots=await p.evaluate(m=>{
       const rows=timeline(m),picks=m===0?rows.slice(9,32):m===1?[...rows.slice(11,27),...rows.slice(80,96)]:rows.slice(12,60);
       const W=194,H=146;
       size(2*W,2*H);
       return (m===0?[-77]:[-84,49,2,73]).map((angle,j)=>{
         const board=document.createElement('canvas'),b=board.getContext('2d');
         board.width=(W+2)*6;board.height=(H+2)*Math.ceil(picks.length/6);
         b.fillStyle='#0b1320';b.fillRect(0,0,board.width,board.height);
         picks.forEach((r,i)=>{
           const x=i%6*(W+2),y=Math.floor(i/6)*(H+2);
           paint(rows,rows.indexOf(r),angle,0,j===2,j===3);
           b.drawImage(canvas,x,y,W,H);
           b.fillStyle=r.beat?'#ffcd7a':'#d3e3f8';b.fillText(r.phase+' '+r.t,x+5,y+12);
         });
         return board.toDataURL().split(',')[1];
       });
     },m);
     shots.forEach((v,j)=>write('trace-'+m+'-'+j+'.png',v));
   }
   assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
async function film(p){
 fs.mkdirSync(path.join(dir,'film'),{recursive:true});
 await p.evaluate(()=>{
   const w=367,h=288,panel=document.createElement('canvas'),b=panel.getContext('2d');
   panel.width=w*3+6;panel.height=h+37;size(w*2,h*2);
   const takes=[1,2,3].map(m=>timeline(m));
   window.shot=t=>{
     b.fillStyle='#0b1524';b.fillRect(0,0,panel.width,panel.height);
     b.textAlign='center';b.font='19px Cambria';b.imageSmoothingQuality='high';
     takes.forEach((rows,m)=>{
       const idx=Math.min(rows.length-1,m===0?t:Math.max(0,t-14*m)),r=rows[idx];
       const x=(w+3)*m;
       paint(rows,idx,[-56,-76,-84][m]);
       b.drawImage(canvas,x,37,w,h);
       b.fillStyle=r.beat?'#ffcb71':'#ffefd3';
       b.fillText(['Shield and shaft','Forward throw','Back throw'][m],x+w/2,25);
       if(r.beat)b.fillRect(x,34,w,3);
     });
     return panel.toDataURL().split(',')[1];
   };
 });
 for(let t=0;t<117;t++)write('film/'+t+'.png',await p.evaluate(i=>window.shot(i),t));
}
