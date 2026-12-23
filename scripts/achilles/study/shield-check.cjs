const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
const dir=path.resolve(__dirname,'../../../artifacts/achilles/redesign/shields');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-background-networking','--renderer-process-limit=1']});
 try{
 const p=await browser.newPage({viewport:{width:1290,height:1350}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.join(dir,'index.html')).href);
 assert.deepEqual(errors,[]);
 await p.addStyleTag({content:'main{padding-bottom:20px}#sheet{padding:12px 0} #grid button[aria-pressed=true]{border-color:transparent;background-color:#1d2a40} #grid button:hover{background-color:#1d2a40}'});
 const rect=await p.locator('#sheet').boundingBox();
 await p.screenshot({path:path.join(dir,'shields.png'),clip:{x:0,y:0,width:1290,height:rect.height+18}});
 await p.locator('style').last().evaluate(el=>el.remove());
 await p.locator('section').screenshot({path:path.join(dir,'sample.png')});
 const names=await p.evaluate(()=>{
    const out=[];
    for(let i=0;i<14;i++){
        document.querySelectorAll('[data-index]')[i].click();
        const row=[];
        for(const b of document.querySelectorAll('#poses button')){
            b.click(); const initial=stage.toDataURL().length;
            damage.value=120;damage.dispatchEvent(new Event('input'));
            const full=stage.toDataURL().length;
            if(initial===full||full<20000)throw Error('render issue '+i);
            damage.value=0;row.push(initial);
        }
        out.push(row);
    }
    return out;
 });
 console.log('Compared 14 shield options in each pose at 0 and 120%');
 for (let i=0;i<3;i++)assert.equal(new Set(names.map(row=>row[i])).size,14);
 await p.setViewportSize({width:380,height:870});
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),380);
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
