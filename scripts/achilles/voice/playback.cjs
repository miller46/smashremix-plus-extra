/* Offline check of the voice rehearsal. No recorded actor is required. */
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/voice', process.argv[2]||'A09');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
  const page=await browser.newPage({viewport:{width:1030,height:820}}),errors=[];
  page.on('pageerror',e=>errors.push(e.stack));
  await page.goto(pathToFileURL(path.join(dir,'index.html')).href);
  assert.deepEqual(errors,[]);
  for(let i=0;i<4;i++){
   await page.locator('nav button').nth(i).click();
   assert.equal(await page.evaluate(()=>index),i);
   assert.equal(await page.evaluate(()=>Object.keys(takes).length),0);
   await page.screenshot({path:path.join(dir,'cue-'+i+'.png'),fullPage:true});
   await page.locator('#play').click();
   await page.waitForFunction(()=>playing&&ac?.state==='running'&&announcement);
   assert.equal(await page.evaluate(()=>sources.length),Number(i!==3));
   await page.waitForFunction(()=>!playing);
   assert.ok(await page.evaluate(()=>$('#time').textContent.startsWith('Tick '+end()+' ')));
   console.log(i,await page.locator('h2').innerText(),await page.locator('#time').innerText());
  }
  await page.locator('nav button').first().click();
  await page.locator('#hear').uncheck();
  await page.locator('#play').click();
  assert.equal(await page.evaluate(()=>sources.length),0);
  await page.locator('#cue').click();
  assert.ok((await page.locator('#time').innerText()).startsWith('Tick 24 '));
  await page.setViewportSize({width:390,height:780});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.screenshot({path:path.join(dir,'phone.png'),fullPage:true});
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
