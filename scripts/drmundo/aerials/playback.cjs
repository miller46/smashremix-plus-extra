// Verify the self-contained comparison offline. Rasterize every sampled frame,
// then run the timeline clock continuously at 60 game ticks per second.
const {chromium}=require('playwright'),assert=require('node:assert/strict')
const path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs')
const dir=process.argv[2]
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']})
 try{
  const p=await browser.newPage({viewport:{width:1120,height:810}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(path.join(dir,'index.html')).href)
  assert.deepEqual(errors,[])
  await p.locator('#cuts button').nth(4).click()
  await p.locator('#chapters button').nth(1).click()
  assert.equal(await p.inputValue('#scrub'),'29')
  await p.locator('#next').click()
  await p.keyboard.press('ArrowLeft')
  await p.locator('#boxes').click()
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=true]').waitFor()
  assert.equal(await p.evaluate(()=>Object.keys(sounds).length),6)
  await p.evaluate(()=>playCue({slot:'LANDING_DAIR',k:3}))
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=false]').waitFor()
  await p.screenshot({path:path.join(dir,'contact.png')})
  await p.locator('#boxes').click()
  await p.locator('#chapters button').nth(2).click()
  await p.evaluate(()=>seek(t+3))
  await p.screenshot({path:path.join(dir,'viewer.png')})
  const still=await p.evaluate(()=>{
    const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
    const W=160,H=158
    canvas.width=1120;canvas.height=5*(H+22)
    ctx.fillStyle='#191725';ctx.fillRect(0,0,canvas.width,canvas.height)
    const times=[[3,7,10,14,20,3,6],[3,7,11,14,17,3,9],[5,8,10,12,16,3,7],
                 [4,7,9,12,20,3,6],[4,8,13,16,19,6,13]]
    const c=document.createElement('canvas');c.width=W;c.height=H
    for(let i=0;i<cuts.length;i++){
      const [,s,,name]=cuts[i],y=(H+22)*i
      ctx.fillStyle='#c5ff8f';ctx.font='600 15px Segoe UI'
      ctx.fillText(s+'    /    '+name,12,19+y)
      ctx.fillStyle='#c2bbcf';ctx.fillText('Landing  ·  '+actor.marks['LANDING_'+s].END+' frames',812,19+y)
      ctx.fillStyle='#242034';ctx.fillRect(800,y+22,320,H)
      for(let j=0;j<7;j++){
        const cfg={slot:j>4?'LANDING_'+s:s,t:times[i][j],W,H,angle:-81,center:0,ground:j>4?150:130,scale:.098}
        c.getContext('2d').putImageData(new ImageData(draw(actor,cfg),W,H),0,0)
        ctx.drawImage(c,j*W,y+22)
      }
      ctx.fillStyle='#615777';ctx.fillRect(800,y+172,320,1)
    }
    return canvas.toDataURL().split(',')[1]
  })
  fs.writeFileSync(path.join(dir,'overview.png'),Buffer.from(still,'base64'))
  await p.locator('#scale').click()
  const report=await p.evaluate(async()=>{
    const results=[]
    toggle(false)
    for(const facing of [-85,85]){
      $('#view').value=facing
      for(let j=0;j<cuts.length;j++)for(const mode of ['plant','full']){
        $('#mode').value=mode
        $('#jump').selectedIndex=facing>0?1:0
        select(j)
        for(const frame of seq)for(const prior of [false,true]){
          const [img]=get(frame,prior)
          if(img.data.length!==W*H*4)throw Error('raster size')
        }
        const seen=new Set()
        const length=seq.length
        toggle(true)
        const start=performance.now()
        while(performance.now()-start<(length+4)*1000/60){
          await new Promise(r=>requestAnimationFrame(r))
          seen.add(t)
        }
        toggle(false)
        results.push({name:cuts[j][0],mode,facing,length,rendered:length,displayed:seen.size,
           actions:[...new Set(seq.map(a=>a.slot))]})
      }
    }
    $('#mode').value='z'
    for(const [speed,slot] of [[31,'LANDING_LIGHT'],[32,'LANDING_HEAVY'],[10,'IDLE']]){
      $('#speed').value=speed
      select(4)
      if(seq[35].slot!==slot)throw Error('cancel')
      for(const frame of seq.slice(35)){get(frame,false);get(frame,true)}
    }
    $('#mode').value='plant'
    $('#speed').value=31
    for(let j=0;j<cuts.length;j++){
      select(j)
      const s=cuts[j][1],m=actor.marks[s]
      for(const k of [0,m.AUTO_CANCEL_OFF-1,m.AUTO_CANCEL_OFF,m.AUTO_CANCEL_ON-1,m.AUTO_CANCEL_ON]){
        $('#cut').value=k
        $('#cut').oninput()
        if(seq[t].slot!==(k>=m.AUTO_CANCEL_OFF&&k<m.AUTO_CANCEL_ON?'LANDING_'+s:'LANDING_LIGHT'))throw Error('autocancel')
      }
    }
    return results
  })
  fs.writeFileSync(path.join(dir,'playback.json'),JSON.stringify(report,null,2))
  assert.equal(report.length,20)
  assert(report.every(r=>r.displayed>=r.length*.65))
  await p.setViewportSize({width:375,height:780})
  await p.locator('#cuts button').nth(2).click()
  await p.locator('#chapters button').nth(1).click()
  await p.locator('#view').selectOption('0')
  await p.locator('#scale').click()
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375)
  await p.screenshot({path:path.join(dir,'mobile.png')})
  assert.deepEqual(errors,[])
  console.log('20 sequences, both directions, desktop, narrow viewport and controls passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
