const puppeteer = require('puppeteer-core');
const assert = require('node:assert/strict');
const {execSync}=require('node:child_process');
(async()=>{
  const browser=await puppeteer.launch({
    executablePath:process.env.CHROME_PATH || execSync('command -v google-chrome || command -v chromium').toString().trim(),
    headless:true,args:['--no-sandbox']
  });
  try{
    const page=await browser.newPage();
    const errors=[],requests=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>requests.push([r.method(),r.url()]));
    const origin='http://127.0.0.1:8767';
    await page.goto(origin+'/');
    await page.waitForFunction(()=>document.querySelector('#drawing path[d]'),{timeout:120000});
    let last=await page.$eval('#drawing path',e=>e.getAttribute('d'));
    for(const [text,w,h] of [['Handwriting',1280,800],['Hello from Wilmington',390,844],['XYZ and 123',390,844]]){
      await page.setViewport({width:w,height:h});
      await page.focus('#hiddenInput');
      await page.keyboard.press('Home');
      await page.keyboard.down('Shift');
      await page.keyboard.press('End');
      await page.keyboard.up('Shift');
      await page.keyboard.type(text);
      await page.waitForFunction(value=>document.querySelector('#drawing svg')?.getAttribute('aria-label')===value,
        {timeout:120000},text);
      const d=await page.$eval('#drawing path',e=>e.getAttribute('d'));
      assert.notEqual(d,last);
      assert.match(d,/^M/);
      assert.ok(d.length>50);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      last=d;
    }
    assert.equal(errors.length,0,errors.join('\n'));
    assert.equal(await page.evaluate(() => document.querySelectorAll('.falling-pop, #sparkle-container, #motion').length), 0);
    assert.ok(requests.every(([,url])=>!url.endsWith('/pop.png')));
    assert.ok(requests.some(([,url])=>url.endsWith('/weights.bin')));
    assert.ok(requests.every(([method,url])=>method==='GET'&&url.startsWith(origin+'/')));
    console.log('Real weights rendered the clock and three different phrases in desktop/mobile Chromium; no input left the browser.');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
