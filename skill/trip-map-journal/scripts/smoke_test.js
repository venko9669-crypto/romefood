// Headless check of the built page. Setup once:  npm i jsdom@24 leaflet@1.9.4
// Run:  node smoke_test.js path/to/index.html path/to/photos.json
const {JSDOM}=require('jsdom');const fs=require('fs');
let html=fs.readFileSync(process.argv[2]||'index.html','utf8');
html=html.replace(/<script src="[^"]*leaflet[^"]*"><\/script>/,'<script>'+fs.readFileSync(require.resolve('leaflet/dist/leaflet.js'),'utf8')+'</script>');
let ph='{}';try{ph=fs.readFileSync(process.argv[3]||'photos.json','utf8')}catch(e){}
const dom=new JSDOM(html,{url:'https://example.github.io/trip/',runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){
 w.fetch=u=>Promise.resolve(u.includes('routing')?{ok:true,json:()=>Promise.resolve({code:'Ok',routes:[{distance:5000,geometry:{coordinates:[[0,0],[0.01,0.01]]}}]})}:{ok:true,json:()=>Promise.resolve(JSON.parse(ph))});
 delete w.IntersectionObserver;w.SVGSVGElement.prototype.createSVGRect=()=>({});w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=()=>{}}});
const w=dom.window;let errs=0;w.addEventListener('error',e=>{errs++;console.log('ERROR',e.message)});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{await wait(400);const d=w.document;
 console.log('title:',d.title,'| cards:',d.querySelectorAll('.card').length,'| pins:',d.querySelectorAll('.pin').length);
 for(const k of [...d.querySelectorAll('#days button')].map(x=>x.dataset.d)){const b=d.querySelector(`#days [data-d="${k}"]`);const name=b.textContent.trim();b.click();await wait(150);
  console.log('tab',name,'→ stops',d.querySelectorAll('.stop').length,'rows',d.querySelectorAll('.arow,.jrow').length,'numbered',d.querySelectorAll('.num').length)}
 d.querySelector('[data-d="-1"]').click();
 const cb=d.querySelector('input[data-v]');if(cb){cb.checked=!cb.checked;cb.dispatchEvent(new w.Event('change',{bubbles:true}))}
 console.log(errs?`FAILED: ${errs} error(s)`:'OK: no script errors');process.exit(errs?1:0)})();
