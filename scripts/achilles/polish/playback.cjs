/* Exercise the local screen, actual compressed recording and game-speed poses. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/polish');
const save=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const page=await browser.newPage({viewport:{width:1080,height:858}}),errors=[];
   page.on('pageerror',e=>errors.push(e.stack));
   await page.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);
   await page.evaluate(()=>{window.calls=0;voice.addEventListener('playing',()=>window.calls++)});
   await page.locator('#lock').click();
   await page.waitForFunction(()=>!playing&&voice.ended&&calls===1);
   assert.ok(await page.evaluate(()=>move==='SELECTED'&&t===96&&Math.abs(voice.duration-1.137)<.001));
   await page.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await page.locator('#back').click();
   assert.equal(await page.locator('#scrub').inputValue(),'95');
   await page.locator('#next').click();
   await page.locator('#hear').click();
   await page.waitForFunction(()=>calls===2);
   await page.locator('#mute').check();await page.locator('#side').click();
   assert.ok(await page.evaluate(()=>voice.paused&&angle===-75));
   await page.setViewportSize({width:380,height:810});
   await page.locator('nav button').last().click();
   await page.evaluate(()=>seek(27));
   await page.screenshot({path:path.join(dir,'phone.png'),fullPage:true});
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await page.setViewportSize({width:980,height:840});
   const stats=await page.evaluate(async()=>{
    const report=[];
    for(const key of Object.keys(labels)){
     for(const rate of (['SELECTED','LOSS'].includes(key)?[1,.5]:[1])){
      $('#rate').value=String(rate);select(key,false);
      const start=performance.now(),loop=['IDLE','LOSS'].includes(key);
      let prev=0,wraps=0,count=0;
      for(;;){
       await new Promise(r=>requestAnimationFrame(r));
       count++;if(t<prev)wraps++;
       if(!playing||wraps>=2)break;
       prev=t;
       if(performance.now()-start>10000)throw Error('Stalled on '+key);
      }
      play(false);report.push([key,rate,t,count,wraps,Math.round(performance.now()-start)]);
     }
    }
    return report;
   });
   console.log(stats);fs.writeFileSync(path.join(dir,'playback.json'),JSON.stringify(stats));
   const images=await page.evaluate(()=>{
    const tile=document.createElement('canvas'),pen=tile.getContext('2d');
    const board=document.createElement('canvas'),g=board.getContext('2d'),w=184,h=159;
    board.width=6*w;board.height=4*h;tile.width=w*2;tile.height=h*2;
    return ['SELECTED','LOSS'].flatMap(key=>[initial[key],-80].map(a=>{
      g.fillStyle='#18283c';g.fillRect(0,0,board.width,board.height);
      for(let j=0;j<24;j++){
       const x=j%6*w,y=Math.floor(j/6)*h,f=Math.round(j*actor.lengths[key]/23);
       paint(pen,key,f,a,tile.width,tile.height);
       g.drawImage(tile,x,y,w,h);g.fillStyle='#ffcf89';g.fillText(f,x+6,y+15);
      }
      return board.toDataURL().split(',')[1];
    }));
   });
   images.forEach((data,i)=>save('trace-'+i+'.png',data));
   await page.evaluate(()=>{
    const panel=document.createElement('canvas'),g=panel.getContext('2d');
    const tile=document.createElement('canvas'),pen=tile.getContext('2d');
    const w=390,h=315;
    panel.width=w*2+3;panel.height=h+42;tile.width=w*2;tile.height=h*2;
    window.pair=frame=>{
     g.fillStyle='#101b2c';g.fillRect(0,0,panel.width,panel.height);
     for(const [i,key] of ['SELECTED','LOSS'].entries()){
      const x=(w+3)*i, f=i?frame%58:Math.min(frame,96);
      const bg=g.createRadialGradient(x+w/2,h*.63,10,x+w/2,h*.64,w*.6);
      bg.addColorStop(0,'#3a506b');bg.addColorStop(1,'#1c2c43');
      g.fillStyle=bg;g.fillRect(x,42,w,h);
      paint(pen,key,f,initial[key],tile.width,tile.height);g.drawImage(tile,x,42,w,h);
      g.font='bold 13px Segoe UI';g.fillStyle='#ffcc7a';g.fillText(i?'DEFEAT':'SELECT',x+18,26);
      g.font='20px Cambria';g.fillStyle='#fff2da';g.textAlign='right';
      g.fillText(i?'The glare':'Αχιλλέας',x+w-19,27);g.textAlign='left';
     }
     return panel.toDataURL().split(',')[1];
    }
   });
   fs.mkdirSync(path.join(dir,'frames'),{recursive:true});
   for(let i=0;i<116;i+=2)save('frames/'+i+'.png',await page.evaluate(f=>window.pair(f),i));
   assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
