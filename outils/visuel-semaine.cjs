const { chromium } = require('playwright');
const fs=require('fs');
const S=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];
const b64=f=>'data:image/svg+xml;base64,'+fs.readFileSync(f).toString('base64');
const T={chocolat:{bg:'#3D2410',fg:'#F1E8DB',k:'#E09A6E',sub:'#d9c7b6',logo:b64('gestorent-logo-horizontal-sombre.svg')},
         clair:{bg:'#F1E8DB',fg:'#3D2410',k:'#8E4A26',sub:'#5c4330',logo:b64('gestorent-logo-horizontal.svg')}};
const CTA={fr:{p:'Essai gratuit 30 jours, sans carte bancaire',u:'gestorent.ch'},de:{p:'30 Tage gratis testen, ohne Kreditkarte',u:'gestorent.ch/de'}};
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
for(const j of S.jours){const t=T[j.theme_visuel];fs.mkdirSync(`${out}/${j.date}`,{recursive:true});
for(const lang of ['fr','de']){const v=j[lang].visuel,c=CTA[lang];
await pg.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&display=swap" rel="stylesheet"><style>
body{margin:0;width:1080px;height:1350px;background:${t.bg};color:${t.fg};font-family:Manrope,system-ui,sans-serif;display:flex;flex-direction:column;padding:84px 96px;box-sizing:border-box}
img{height:84px;align-self:flex-start}
.k{margin-top:80px;font-size:44px;color:${t.k};font-weight:700}
h1{font-size:84px;line-height:1.08;margin:20px 0 48px;font-weight:800;letter-spacing:-2px}
ul{list-style:none;padding:0;margin:0}li{font-size:38px;margin:18px 0;padding-left:56px;position:relative;line-height:1.25}
li:before{content:'';position:absolute;left:0;top:12px;width:26px;height:26px;border-radius:50%;background:#C4754A}
.p{margin-top:auto;font-size:38px;font-weight:700}
.u{margin-top:36px;display:inline-block;align-self:flex-start;background:#C4754A;color:#fff;font-size:42px;font-weight:800;padding:22px 44px;border-radius:999px}
</style></head><body><img src="${t.logo}"><div class="k">${v.k}</div><h1>${v.h}</h1><ul>${v.b.map(x=>`<li>${x}</li>`).join('')}</ul><div class="p">${c.p}</div><div class="u">${c.u}</div></body></html>`,{waitUntil:'networkidle'});
const ov=await pg.evaluate(()=>document.body.scrollHeight>1350);if(ov)console.log('DEBORDE',j.date,lang);
await pg.screenshot({path:`${out}/${j.date}/gestorent-${j.date}-${lang}.png`});}}
await br.close();})();
