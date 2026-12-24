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
  await p.locator('#cuts button').nth(3).click()
  await p.getByText("Release · 10%").click()
  assert.equal(await p.inputValue('#scrub'),'78')
  await p.locator('#next').click()
  await p.keyboard.press('ArrowLeft')
  await p.locator('#boxes').click()
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=true]').waitFor()
  assert.equal(await p.evaluate(()=>Object.keys(sounds).length),3)
  await p.evaluate(()=>playCue({slot:'THROW_B',k:18}))
  await p.locator('#audio').click()
  await p.locator('#audio[aria-pressed=false]').waitFor()
  await p.screenshot({path:path.join(dir,'contact.png')})
  await p.locator('#boxes').click()
  await p.evaluate(()=>seek(t-3))
  await p.screenshot({path:path.join(dir,'viewer.png')})
  await p.locator('#when').selectOption('13')
  await p.locator('#cut').press('End')
  assert.equal(await p.evaluate(()=>seq[t].slot),'THROW_B')
  assert.equal(await p.inputValue('#cut'),'58')
  await p.locator('#scale').click()
  const report=await p.evaluate(async()=>{
    const results=[]
    toggle(false)
    for(const facing of [-85,85]){
      $('#view').value=facing
      for(let j=0;j<cuts.length;j++){
        $('#when').value=facing>0?'13':'10'
        $('#cut').value=facing>0?'0':'26'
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
  assert.equal(report.length,8)
  assert(report.every(r=>r.displayed>=r.length*.65))
  await p.setViewportSize({width:375,height:780})
  await p.locator('#cuts button').nth(2).click()
  await p.locator('#chapters button').nth(1).click()
  await p.locator('#view').selectOption('0')
  await p.locator('#scale').click()
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375)
  await p.screenshot({path:path.join(dir,'mobile.png')})
  assert.deepEqual(errors,[])
  console.log('8 sequences, both directions, desktop, narrow viewport and controls passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
