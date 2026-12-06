const { chromium } = require('playwright');
const L = {
 fr: { k:'Propriétaire en Suisse ?', h:'Vos loyers suivis.<br>Sans tableur.', b:['QR-factures prêtes en un clic','Relevés bancaires camt rapprochés','Décomptes de charges selon le droit suisse'], p:'Essai gratuit 30 jours, sans carte bancaire', c:'Ensuite : gratuit pour 1 location · CHF 25.– / mois jusqu’à 10 locations', u:'gestorent.ch' },
 de: { k:'Vermieter in der Schweiz?', h:'Mietzinse im Griff.<br>Ohne Excel.', b:['QR-Rechnungen mit einem Klick','camt-Bankauszüge automatisch abgeglichen','Nebenkostenabrechnung nach Schweizer Mietrecht'], p:'30 Tage gratis testen, ohne Kreditkarte', c:'Danach: gratis für 1 Vermietung · CHF 25.– / Monat bis 10 Vermietungen', u:'gestorent.ch/de' }
};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
const logo='data:image/svg+xml;base64,'+require('fs').readFileSync('logo.svg').toString('base64');
for(const [lang,t] of Object.entries(L)){
await pg.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&display=swap" rel="stylesheet"><style>
body{margin:0;width:1080px;height:1350px;background:#3D2410;color:#F1E8DB;font-family:Manrope,system-ui,sans-serif;display:flex;flex-direction:column;padding:84px 96px;box-sizing:border-box}
img{height:84px;align-self:flex-start}
.k{margin-top:80px;font-size:44px;color:#d08a5c;font-weight:700}
h1{font-size:92px;line-height:1.05;margin:20px 0 48px;font-weight:800;letter-spacing:-2px}
ul{list-style:none;padding:0;margin:0}li{font-size:38px;margin:16px 0;padding-left:56px;position:relative}
li:before{content:'';position:absolute;left:0;top:14px;width:26px;height:26px;border-radius:50%;background:#C4754A}
.p{margin-top:auto;font-size:38px;font-weight:700}.c{font-size:34px;color:#d9c7b6;margin-top:10px}
.u{margin-top:40px;display:inline-block;align-self:flex-start;background:#C4754A;color:#fff;font-size:42px;font-weight:800;padding:22px 44px;border-radius:999px}
</style></head><body><img src="${logo}"><div class="k">${t.k}</div><h1>${t.h}</h1><ul>${t.b.map(x=>`<li>${x}</li>`).join('')}</ul><div class="p">${t.p}</div><div class="c">${t.c}</div><div class="u">${t.u}</div></body></html>`,{waitUntil:'networkidle'});
await pg.screenshot({path:`gestorent-social-${lang}.png`});}
await b.close();})();
