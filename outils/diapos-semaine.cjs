const { chromium } = require('playwright');const fs=require('fs');
const V=JSON.parse(fs.readFileSync(process.argv[2]));const S=JSON.parse(fs.readFileSync(process.argv[3]));const out=process.argv[4];
const b64=f=>'data:image/svg+xml;base64,'+fs.readFileSync(f).toString('base64');
const T={chocolat:{bg:'#3D2410',fg:'#F1E8DB',k:'#E09A6E',s:'#e6d6c6',logo:b64('gestorent-logo-horizontal-sombre.svg')},clair:{bg:'#F1E8DB',fg:'#3D2410',k:'#8E4A26',s:'#5c4330',logo:b64('gestorent-logo-horizontal.svg')}};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const j of S.jours){const t=T[j.theme_visuel];const dir=`${out}/${j.date}/diapos`;fs.mkdirSync(dir,{recursive:true});
for(const l of ['fr','de']){const arr=V[j.date][l].diapos;fs.writeFileSync(`${out}/${j.date}/voix-${l}.txt`,V[j.date][l].voix+'\n');
for(let i=0;i<arr.length;i++){const d=arr[i];
await pg.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&display=swap" rel="stylesheet"><style>body{margin:0;width:1080px;height:1920px;background:${t.bg};color:${t.fg};font-family:Manrope,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 100px;box-sizing:border-box}
img{position:absolute;top:150px;left:100px;height:80px}.k{font-size:52px;color:${t.k};font-weight:700}h1{font-size:112px;line-height:1.05;margin:30px 0;font-weight:800;letter-spacing:-2px;hyphens:manual}.s{font-size:50px;color:${t.s};line-height:1.35}.u{margin-top:60px;display:inline-block;background:#C4754A;color:#fff;font-size:60px;font-weight:800;padding:28px 56px;border-radius:999px;align-self:flex-start}</style></head><body><img src="${t.logo}"><div class="k">${d.k}</div><h1>${d.h}</h1>${d.s?`<div class="s">${d.s}</div>`:''}${d.u?`<div class="u">${d.u}</div>`:''}</body></html>`,{waitUntil:'networkidle'});
const w=await pg.evaluate(()=>document.body.scrollWidth>1080||[...document.querySelectorAll('h1,.s,.k')].some(e=>e.scrollWidth>e.clientWidth+2));if(w)console.log('DEBORDE',j.date,l,i);
await pg.screenshot({path:`${dir}/v-${l}-${i}.png`});}}}await b.close();})();
