/* UI and projection tests on the generated local review page. --film writes preview frames. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/specials');
const write=(name,data)=>fs.writeFileSync(path.join(dir,name),Buffer.from(data,'base64'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
   const p=await browser.newPage({viewport:{width:1100,height:890}}),errors=[];
   p.on('pageerror',e=>errors.push(e.stack));
   await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
   assert.deepEqual(errors,[]);
   await p.evaluate(()=>seek(46));
   await p.locator('#boxes').check();
   await p.locator('#damage').fill('120');
   assert.match(await p.locator('#score').innerText(),/30%/);
   await p.screenshot({path:path.join(dir,'viewer.png'),fullPage:true});
   await p.locator('nav button').nth(1).click();
   await p.evaluate(()=>seek(16));
   assert.match(await p.locator('#score').innerText(),/8%/);
   await p.locator('#next').click();
   assert.equal(await p.locator('#scrub').inputValue(),'17');
   await p.locator('#prev').click();
   await p.setViewportSize({width:375,height:860});
   await p.screenshot({path:path.join(dir,'mobile.png'),fullPage:true});
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375);
   await p.locator('#terrain button').last().click();
   await p.locator('nav button').last().click();
   await p.locator('#variants button').first().click();
   await p.locator('#angles button').first().click();
   assert.deepEqual(await p.evaluate(()=>[current,variant,air,az]),[2,0,true,-90]);
   console.log(await p.evaluate(()=>{
     const results=[];
     for(let m=0;m<3;m++)for(let k=0;k<options[m].length;k++)for(const h of [false,true]){
       choose(m,k,h);
       let left=1,top=1;
       const W=1040,H=420,cam=camera(W,H,m,k,h,-90);
       for(const r of seq){
         const {offset,ground}=cam.view(r),frame=actor.frames[r.key];
         if(!frame)throw new Error('No pose '+r.key);
         // The worst projected width over all drag angles is the horizontal radius.
         for(const [j,x,y,z] of actor.v){
           const [a,b,c]=frame[j];
           const X=a[0]*x+a[1]*y+a[2]*z+a[3],Y=b[0]*x+b[1]*y+b[2]*z+b[3],Z=c[0]*x+c[1]*y+c[2]*z+c[3];
           left=Math.min(left,.5-Math.hypot(X,Z+offset)*cam.scale/W);
           top=Math.min(top,(ground-Y*cam.scale)/H);
         }
       }
       results.push([m,k,+h,seq.length,Math.round(left*W),Math.round(top*H)]);
       seek(seq.findIndex(r=>r.damage));
       if(!$('#score').textContent.includes('%'))throw new Error('No contact');
     }
     return results;
   }));
   if(process.argv.includes('--play')){
     console.log(await p.evaluate(async()=>{
       const passed=[];
       $('#speed').value='1';
       $('#boxes').checked=false;
       $('#damage').value=0;
       for(let m=0;m<3;m++)for(let k=0;k<options[m].length;k++)for(const h of [false,true]){
         angle(h?75:-90);
         choose(m,k,h);
         run(true);
         const start=performance.now(),reps=(m===2||m===0&&k===2)?2:1;
         let loops=0,prev=0;
         while(loops<reps){
           await new Promise(resolve=>requestAnimationFrame(resolve));
           if(prev>i)loops++;
           prev=i;
           if(performance.now()-start>7500)throw Error('Playback stalled');
         }
         run(false);
         passed.push([m,k,+h,loops,Math.round(performance.now()-start)]);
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
    size(600,440);
    const board=document.createElement('canvas');
    board.width=906;board.height=256;
    const b=board.getContext('2d');
    b.imageSmoothingQuality='high';
    const takes=[timeline(0,2,false),timeline(1,1,false),timeline(2,1,false)];
    const offset=[0,46,69];
    b.fillStyle='#0c1524';b.fillRect(0,0,906,256);
    b.textBaseline='middle';
    takes.forEach((_,j)=>{
      const x=303*j;
      b.font='bold 15px Segoe UI';b.fillStyle='#ffcc76';
      b.fillText(['B','↓ B','↑ B'][j],x+12,18);
      b.fillStyle='#fff2d5';b.font='bold 19px Cambria';
      b.fillText(['Pelian Rush','Bronze Reversal','Skybreaker'][j],x+49,18);
    });
    window.shoot=t=>{
      takes.forEach((rows,m)=>{
        let j=t-offset[m];
        // Keep breathing at either end of the take.
        if(j<0||j>=rows.length){
          const tick=j<0?84+j:j-rows.length+22;
          paint([{...rows[0],key:'IDLE'+((tick+96)%96),cues:[]}],0,[-78,-56,-76][m],m,m?1:2,false,0,false,true);
        }else paint(rows,j,[-78,-56,-76][m],m,m?1:2,false,0,false,true);
        b.drawImage(canvas,303*m,36,300,220);
      });
      return board.toDataURL().split(',')[1];
    };
  });
  for(let t=0;t<180;t++)write('film/'+t+'.png',await p.evaluate(k=>window.shoot(k),t));
  // Strips at gameplay scale include all transition frames and the active ticks.
  for(const h of [false,true])for(let m=0;m<3;m++){
    write('motion-'+m+'-'+Number(h)+'.png',await p.evaluate(([m,h])=>{
      const board=document.createElement('canvas'),b=board.getContext('2d');
      const n=m===2?1:options[m].length;
      board.width=1368;board.height=99*(m===2?12:m===0?15:10);
      b.fillStyle='#141c2a';b.fillRect(0,0,board.width,board.height);
      size(300,190);
      for(let j=0;j<n;j++){
        const k=m===2?1:j,rows=timeline(m,k,h);
        const ids=m===2?Array.from({length:108},(_,i)=>i+3):
          Array.from({length:45},(_,i)=>i+Math.max(4,rows.findIndex(r=>r.damage)-13));
        ids.forEach((q,l)=>{
          if(q>=rows.length)return;
          const x=l%9*152,y=(j*5+Math.floor(l/9))*99;
          paint(rows,q,h?70:-79,m,k,h,0,false,true);
          b.drawImage(canvas,x,y,150,95);
          if(rows[q].damage){b.fillStyle='#ffcd72';b.fillRect(x,y+94,150,1)}
        });
      }
      return board.toDataURL().split(',')[1];
    },[m,h]));
  }
}
