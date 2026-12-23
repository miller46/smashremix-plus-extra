/* Exercise the standalone player, render pose strips and a five-panel reel. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/fury');
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const p=await browser.newPage({viewport:{width:1100,height:890}}),errors=[];
   p.on('pageerror',e=>errors.push(e.stack));
   await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);
   await p.locator('#beats button').nth(2).click();
   assert.equal(await p.locator('#scrub').inputValue(),'40');
   await p.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await p.locator('#next').click();await p.keyboard.press('ArrowLeft');
   assert.equal(await p.locator('#scrub').inputValue(),'40');
   await p.locator('#sound').check();
   await p.waitForFunction(()=>buffer?.length>0&&audio.state==='running');
   await p.locator('#sound').uncheck();
   await p.locator('#heat').check();
   await p.locator('#fx').uncheck();
   await p.locator('#angles button').nth(3).click();
   assert.equal(await p.evaluate(()=>az),80);
   await p.setViewportSize({width:380,height:814});
   for(let m=0;m<5;m++){
     await p.locator('nav button').nth(m).click();
     await p.locator('#beats button').last().click();
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!playing));
   }
   await p.screenshot({path:path.join(dir,'phone.png'),fullPage:true});
   await p.setViewportSize({width:1040,height:840});
   await p.locator('#heat').uncheck();await p.locator('#fx').check();
   if(process.argv.includes('--play')){
     const runs=await p.evaluate(async()=>{
       const samples=[];
       for(const rate of [1,.5])for(let i=0;i<5;i++){
         document.querySelector('#speed').value=rate===1?'1':'.5';
         choose(i);
         const start=performance.now();let prior=0,n=0;
         for(;;){
           await new Promise(r=>requestAnimationFrame(r));n++;
           if(frame<prior)break;
           prior=frame;
           if(performance.now()-start>10000)throw Error('stalled at '+[i,rate,frame]);
         }
         samples.push([moves[i][1],rate,prior,n,Math.round(performance.now()-start)]);
       }
       return samples;
     });
     console.log(runs);fs.writeFileSync(path.join(dir,'playback.json'),JSON.stringify(runs));
   }
   await p.evaluate(()=>{run(false);window.onresize=null});
   if(process.argv.includes('--review')){
     // Test actual projected bounds at the narrow layout and both profiles.
     const edges=await p.evaluate(()=>{
       const bad=[];
       for(let i=0;i<5;i++)for(const angle of [moves[i][3],-90,0,90]){
         const tile=document.createElement('canvas'),w=344,h=310;
         tile.width=w;tile.height=h;
         const g=tile.getContext('2d');
         for(let t=0;t<=markers(i).END;t++){
           g.clearRect(0,0,w,h);paint(g,i,t,angle,w,h,0,false);
           const data=layer.getContext('2d').getImageData(0,0,w,h).data;
           const edge=k=>data[k*4+3]>0;
           for(let n=0;n<w;n++)if(edge(n)||edge((h-1)*w+n)){bad.push([i,angle,t,'y']);break}
           for(let n=0;n<h;n++)if(edge(n*w)||edge((n+1)*w-1)){bad.push([i,angle,t,'x']);break}
         }
       }
       return bad;
     });
     assert.deepEqual(edges.slice(0,10),[]);
     for(let i=0;i<5;i++)for(let side=0;side<2;side++){
       const shot=await p.evaluate(([i,side])=>{
         const panel=document.createElement('canvas'),b=panel.getContext('2d'),tile=document.createElement('canvas');
         const w=192,h=154;
         panel.width=w*6;panel.height=h*4;tile.width=w*2;tile.height=h*2;
         b.fillStyle='#17263a';b.fillRect(0,0,panel.width,panel.height);
         const angle=side?[85,78,2,0,73][i]:moves[i][3];
         for(let j=0;j<24;j++){
           const x=j%6*w,y=Math.floor(j/6)*h;
           const t=Math.round(j*(i===0?46:i===1?115:69)/23);
           const g=tile.getContext('2d');g.clearRect(0,0,tile.width,tile.height);
           paint(g,i,t,angle,tile.width,tile.height,0,!side);
           b.drawImage(tile,x,y,w,h);
           b.fillStyle='#ffcf89';b.fillText(t,x+6,y+15);
         }
         return panel.toDataURL().split(',')[1];
       },[i,side]);
       write('trace-'+i+'-'+side+'.png',shot);
     }
   }
   if(process.argv.includes('--film'))await film(p);
   assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

async function film(p){
 fs.mkdirSync(path.join(dir,'film'),{recursive:true});
 await p.evaluate(()=>{
   const panel=document.createElement('canvas'),g=panel.getContext('2d'),tile=document.createElement('canvas');
   panel.width=960;panel.height=592;g.imageSmoothingQuality='high';
   const layout=[[0,0,478,298,-66,0],[482,0,478,298,-74,8],[0,302,317,290,-42,64],[321,302,318,290,24,84],[643,302,317,290,-12,104]];
   window.shot=t=>{
     g.fillStyle='#0c1727';g.fillRect(0,0,panel.width,panel.height);
     layout.forEach(([x,y,w,h,a,start],i)=>{
       const end=markers(i).END;
       let k=Math.max(0,t-start);
       if(!i&&k>=108)k-=108;
       k=Math.min(k,end);
       const bg=g.createRadialGradient(x+w/2,y+h*.59,0,x+w/2,y+h*.52,w*.68);
       bg.addColorStop(0,'#354b64');bg.addColorStop(1,'#152438');
       g.fillStyle=bg;g.fillRect(x,y,w,h);
       tile.width=w*2;tile.height=(h-29)*2;
       paint(tile.getContext('2d'),i,k,a,tile.width,tile.height);
       g.drawImage(tile,x,y+29,w,h-29);
       g.fillStyle='#ffcf86';g.textAlign='left';g.font='bold 12px Segoe UI';
       g.fillText(moves[i][1].toUpperCase(),x+16,y+23);
       g.font='19px Cambria';g.textAlign='right';g.fillStyle='#fff0d3';
       g.fillText(moves[i][2],x+w-15,y+24);
     });
     return panel.toDataURL().split(',')[1];
   };
 });
 for(let t=0;t<210;t+=2)write('film/'+t+'.png',await p.evaluate(t=>window.shot(t),t));
}
