import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createSite} from '../app.mjs';
const imagerVersion=JSON.parse(fs.readFileSync(new URL('../../desktop/package.json',import.meta.url),'utf8')).version;
const currentVersion=fs.readFileSync(new URL('../../VERSION',import.meta.url),'utf8').trim();
const imageBase=JSON.parse(fs.readFileSync(new URL('../../config/image-hosting.json',import.meta.url),'utf8'))[currentVersion]||`https://github.com/Transcendenceia/La-Aguja/releases/download/v${currentVersion}/`;
const languages=['en','es','fr','de','pt','it','nl','zh'];
test('locale routes preserve anonymous access, content structure and localised navigation',async()=>{
 const site=createSite();await new Promise(r=>site.server.listen(0,'127.0.0.1',r));
 const base='http://127.0.0.1:'+site.server.address().port;
 try{
  for(const lang of languages){
   for(const route of ['', '/docs','/privacy']){
    const response=await fetch(base+'/'+lang+route);assert.equal(response.status,200);assert.equal(response.headers.get('set-cookie'),null);
    const html=await response.text();assert(html.includes(`<html lang="${lang}">`));
    assert.equal((html.match(/hreflang="(?:en|es|fr|de|pt|it|nl|zh)"/g)||[]).length,16);
    assert(html.includes(`href="/${lang}/docs"`)||lang==='es');
    if(route==='/docs'){
     assert.equal((html.match(/class="doc-section"/g)||[]).length,26);
     assert(html.includes('aguja profile unlock'));assert(html.replace(/<[^>]+>/g,'').replace(/\s+/g,'').includes('Ctrl+Shift+V'));
     assert(html.includes('0.9.11'));assert(html.includes('ENOSPC'));assert(html.includes('YOLO'));assert(html.includes('10,000')||html.includes('10.000')||html.includes('10 000')||html.includes('10000')||html.includes('10 000'));
     assert.equal((html.match(/class="zoom-image"/g)||[]).length,13);assert(html.includes('class="checklist"'));assert(html.includes('id="situation"'));assert(html.includes('property="og:image"'));assert(html.includes('demo-imager-120-walkthrough.webm'));assert(html.includes('demo-rescue-112-walkthrough.webm'));
    }else if(route===''){
     assert(html.includes(`v${imagerVersion}/aguja-flash-imager-${imagerVersion}-win-x64.exe`));
     assert(html.includes(imageBase+`aguja-${currentVersion}-amd64.img.zst`));assert(html.includes(imageBase+`aguja-${currentVersion}-amd64.iso`));assert(!html.includes('Tu LA AGUJA'));
    }
   }
  }
  for(const route of ['/xx/docs','/en/account','/en/../../.env','/assets/%2e%2e%2fen/index.html'])assert.equal((await fetch(base+route)).status,404,route);
  assert.equal((await fetch(base+'/en/docs',{method:'POST'})).status,405);
  const sitemap=await(await fetch(base+'/sitemap.xml')).text();assert.equal((sitemap.match(/<url>/g)||[]).length,24);
 }finally{await site.close();}
});
test('repository language guides are present without translating runnable command blocks',()=>{
 for(const lang of languages){
  const guide=fs.readFileSync(new URL(`../../docs/${lang}/USER-GUIDE.md`,import.meta.url),'utf8');
  assert.equal((guide.match(/^## /gm)||[]).length,26,lang);assert(guide.includes('aguja profile unlock'));assert(guide.includes('aguja doctor'));
 }
 const readme=fs.readFileSync(new URL('../../README.md',import.meta.url),'utf8');assert(readme.includes('English is the primary repository language'));assert(readme.includes('README.es.md'));
});
