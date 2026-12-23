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
  await p.locator('#cuts button').nth(5).click()
  await p.locator('#chapters button').nth(2).click()
  assert.equal(await p.inputValue('#scrub'),'161')
  await p.locator('#next').click()
  await p.keyboard.press('ArrowLeft')
  await p.locator('#boxes').click()
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=true]').waitFor()
  assert.equal(await p.evaluate(()=>Object.keys(sounds).length),4)
  await p.evaluate(()=>playCue({slot:'FSMASH',k:13}))
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=false]').waitFor()
  await p.screenshot({path:path.join(dir,'contact.png')})
  await p.locator('#boxes').click()
  await p.locator('#scrub').press('Home')
  await p.evaluate(()=>seek(16+2*64+11))
  await p.screenshot({path:path.join(dir,'viewer.png')})
  const still=await p.evaluate(()=>{
    const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
    canvas.width=1120;canvas.height=722
    ctx.fillStyle='#191725';ctx.fillRect(0,0,1120,722)
    const rows=[
      ['JAB_1','Say ah',[0,3,6,8,11,14,23]],
      ['DASH_ATTACK','Make way',[0,5,9,12,16,21,30]],
      ['DTILT','Ankle exam',[0,4,8,10,13,19,28]],
      ['FSMASH','Major operation',[0,5,11,15,17,22,36]],
      ['DSMASH','Two patients',[5,10,16,23,28,35,44]]]
    const t=document.createElement('canvas');t.width=160;t.height=122
    for(let i=0;i<rows.length;i++){
      let [slot,name,times]=rows[i]
      ctx.fillStyle='#c5ff8f';ctx.font='600 15px Segoe UI'
      ctx.fillText(name,12,19+144*i)
      for(let j=0;j<times.length;j++){
        const cfg={slot,t:times[j],W:160,H:122,angle:-78,center:0,ground:117,scale:slot.includes('SMASH') ? .087 : .103}
        t.getContext('2d').putImageData(new ImageData(draw(actor,cfg),160,122),0,0)
        ctx.drawImage(t,j*160,144*i+22)
      }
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
      for(let j=0;j<cuts.length;j++){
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
        results.push({name:cuts[j][0],facing,length,rendered:length,displayed:seen.size,
           actions:[...new Set(seq.map(a=>a.slot))]})
      }
    }
    return results
  })
  fs.writeFileSync(path.join(dir,'playback.json'),JSON.stringify(report,null,2))
  assert.equal(report.length,20)
  assert(report.every(r=>r.displayed>=r.length*.65))
  await p.setViewportSize({width:375,height:780})
  await p.locator('#cuts button').nth(7).click()
  await p.locator('#chapters button').nth(1).click()
  await p.locator('#view').selectOption('0')
  await p.locator('#scale').click()
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375)
  await p.screenshot({path:path.join(dir,'mobile.png')})
  assert.deepEqual(errors,[])
  console.log('20 sequences, both directions, desktop, narrow viewport and controls passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
