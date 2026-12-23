const assert=require('node:assert/strict'),{chromium}=require('playwright')
const path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs')
const dir=process.argv[2]
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']})
 try{
  const p=await browser.newPage({viewport:{width:1080,height:810}})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.goto(pathToFileURL(path.join(dir,'index.html')).href)
  assert.deepEqual(errors,[])
  await p.locator('#marks button').nth(1).click()
  assert.equal(await p.inputValue('#scrub'),'14')
  await p.locator('#next').click()
  assert.equal(await p.inputValue('#scrub'),'15')
  await p.keyboard.press('ArrowLeft')
  assert.equal(await p.inputValue('#scrub'),'14')
  await p.locator('#marks button').nth(2).click()
  await p.screenshot({path:path.join(dir,'viewer.png')})
  await p.locator('#scale').click()
  const cycles=await p.evaluate(async()=>{
    const report=[]
    for(const side of [-1,1]){
     if(side>0)$('#face').click()
     for(let j=0;j<moves.length;j++)for(let stance of (j<3?['GROUND','AIR']:[''])){
       if(stance)$('#stance').value=stance
       choose(j);play(true)
       const n=moves[j][2],end=performance.now()+(n+12)*1000/60
       const ticks=new Set()
       while(performance.now()<end){
         await new Promise(r=>requestAnimationFrame(r))
         ticks.add(t)
       }
       play(false)
       report.push({move:moves[j][0],side,stance,displayed:ticks.size,duration:n})
     }
    }
    return report
  })
  assert.equal(cycles.length,16)
  assert(cycles.every(c=>c.displayed>=6))
  const overview=await p.evaluate(()=>{
    let sheet=document.createElement('canvas')
    sheet.width=1120;sheet.height=696
    let ctx=sheet.getContext('2d')
    ctx.fillStyle='#1f1d30';ctx.fillRect(0,0,sheet.width,sheet.height)
    ctx.font='600 15px Segoe UI'
    const views=[[0,[9,13,14,17,20,23,26]],[1,[0,4,7,10,14,18,22]],[2,[0,5,7,9,12,16,22]],[3,[0,6,12,18]],[4,[0,4,16]]]
    for(const [j,times] of views){
      let y=Math.min(j,3)*174
      ctx.fillStyle='#bdf690'
      ctx.fillText(moves[j][3],j===4?650:10,y+22)
      times.forEach((n,k)=>{
        const slot=moves[j][1]+(j<3?'_GROUND':'')
        const offset=n>13?260+(n-14)*32:110
        const scale=j===0?Math.min(.116,75/(offset+300)):.129
        let config={slot,t:n,W:160,H:148,angle:-85,center:j===0?offset:0,scale,ground:130}
        const el=document.createElement('canvas');el.width=160;el.height=148
        el.getContext('2d').putImageData(new ImageData(draw(actor,config),160,148),0,0)
        ctx.drawImage(el,(k+(j===4?4:0))*160,y+26)
      })
    }
    return sheet.toDataURL().split(',')[1]
  })
  fs.writeFileSync(path.join(dir,'overview.png'),Buffer.from(overview,'base64'))
  await p.setViewportSize({width:375,height:760})
  await p.locator('#moves button').nth(1).click()
  await p.locator('#stance').selectOption('AIR')
  await p.locator('#marks button').nth(2).click()
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),375)
  await p.screenshot({path:path.join(dir,'mobile.png')})
  assert.deepEqual(errors,[])
  fs.writeFileSync(path.join(dir,'playback.json'),JSON.stringify(cycles,null,2))
  console.log('16 playback cycles, both directions, desktop, narrow viewport and frame controls passed.')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
