import puppeteer from 'puppeteer-core'
import {once} from 'node:events'
const browser=await puppeteer.launch({executablePath:process.env.CHROME || '/usr/bin/chromium',args:[...(process.env.LOCAL_ISOLATED ? ['--no-sandbox'] : []),'--disable-dev-shm-usage']})
try {
 const page=await browser.newPage()
 await page.setViewport({width:720,height:1280})
 await page.goto(process.argv[3])
 await page.evaluate(()=>document.fonts.ready)
 for(let i=0;i<Number(process.argv[2])*24;i++){
  await page.evaluate(t=>{window.__timelines.sea.seek(t)},i/24)
  if(!process.stdout.write(await page.screenshot({type:'jpeg',quality:95}))) await once(process.stdout,'drain')
 }
} finally {await browser.close()}
