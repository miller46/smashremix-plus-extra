// Local QA of the standalone viewer and continuous sample strips at match scale.
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/motion');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
 const p=await browser.newPage({viewport:{width:1100,height:860}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
 assert.deepEqual(errors,[]);
 await p.locator('#play').click();
 await p.locator('[data-angle="74"]').click();
 await p.locator('#scrub').fill('0');
 await p.screenshot({path:path.join(dir,'viewer.png')});
 await p.locator('#next').click();
 assert.equal(await p.inputValue('#scrub'),'1');
 await p.keyboard.press('ArrowLeft');
 assert.equal(await p.inputValue('#scrub'),'0');
 const review=await p.evaluate(()=>{
    const all=Object.keys(sequences),problems=[];
    for(const key of all){
      if(buttons.find(el=>el.textContent===key))buttons.find(el=>el.textContent===key).click();
      else {more.value=key;more.dispatchEvent(new Event('change'))}
      if(name!==key)throw Error(key);
      const {height,width}=framing();
      let top=0,widest=0;
      for(const [slot,t,h] of seq){
         const m=actor.frames[slot+t];
         for(const [j,x,y,z] of actor.v){
             const [a,b,c]=m[j];
             const coord=v=>x*v[0]+y*v[1]+z*v[2]+v[3];
             top=Math.max(top,coord(b)+h);widest=Math.max(widest,Math.hypot(coord(a),coord(c)-82));
         }
      }
      if(top>height*.918||widest>width/2)problems.push({key,top,height,widest});
    }
    choose('Guard');angle(-90);
    const normal=canvas.toDataURL();$('#heat').value=120;$('#heat').dispatchEvent(new Event('input'));
    if(normal===canvas.toDataURL())throw Error('no rage change');
    $('#flat').click();
    if(canvas.toDataURL()===normal)throw Error('flat display failed');
    $('#flat').click();$('#heat').value=0;
    return {names:all,problems}
 });
 console.log(review);
 assert.deepEqual(review.problems,[]);
 await p.setViewportSize({width:375,height:840});
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375);
 await p.locator('nav button').nth(2).click();
 await p.screenshot({path:path.join(dir,'mobile.png')});
 await p.locator('button[data-angle="-90"]').click();
 const cycles=await p.evaluate(async()=>{
   const elapsed=[];
   for(const name of ['Guard','Walk','Sprint','Jump','Up B']){
     choose(name);setPlay(true);
     const t0=performance.now(),interval=seq.length/60*2000;
     let count=0;
     while(performance.now()-t0<interval){
       await new Promise(r=>requestAnimationFrame(r));count++
     }
     setPlay(false);
     elapsed.push([name,Math.round(count*1000/(performance.now()-t0))]);
   }
   return elapsed;
 });
 console.log('Viewer refreshes per second at 1x',cycles);
 for(const key of ['Guard','Walk','Sprint','Jump','Up B','Double jump','Fast walk','Short steps','Run turn','Turn','Back jump body','Back air jump body']){
    const png=await p.evaluate(key=>{
      const samples=sequences[key],w=104,h=90,cols=12;
      const board=document.createElement('canvas'),g=board.getContext('2d');
      board.width=cols*w;board.height=h*Math.ceil(samples.length/cols);
      g.fillStyle='#1e3047';g.fillRect(0,0,board.width,board.height);
      const tile=document.createElement('canvas'),ctx=tile.getContext('2d');tile.width=w;tile.height=h;
      const scale=key==='Up B'?.052:samples.some(x=>x[2]>0)?.067:.091;
      for(let k=0;k<samples.length;k++){
          const [slot,t,alt]=samples[k];
          const data=draw(actor,{slot:slot+t,angle:-90,width:w,height:h,ground:h-4-alt*scale,scale,offset:-73,elevation:0});
          ctx.putImageData(new ImageData(data,w,h),0,0);g.drawImage(tile,k%cols*w,Math.floor(k/cols)*h);
      }
      return board.toDataURL().split(',')[1];
    },key);
    fs.writeFileSync(path.join(dir,key.replaceAll(' ','-')+'.png'),Buffer.from(png,'base64'));
 }
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
