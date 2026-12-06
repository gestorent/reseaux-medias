const { chromium } = require('playwright');const fs=require('fs');
const logo='data:image/svg+xml;base64,'+fs.readFileSync('logo.svg').toString('base64');
const S={fr:[
 {k:'Propriétaire en Suisse ?',h:'Encore un tableur<br>pour vos loyers ?'},
 {k:'Avec Gestorent',h:'QR-factures<br>en un clic',s:'Prêtes à envoyer à vos locataires'},
 {k:'Avec Gestorent',h:'Paiements<br>rapprochés',s:'Vos relevés bancaires camt lus pour vous'},
 {k:'Avec Gestorent',h:'Décomptes<br>de charges',s:'Selon le droit suisse du bail'},
 {k:'Essai gratuit, sans carte bancaire',h:'Essayez<br>30 jours',s:'Ensuite : gratuit pour 1 location<br>CHF 25.– / mois jusqu’à 10 locations',u:'gestorent.ch'}],
de:[
 {k:'Vermieter in der Schweiz?',h:'Immer noch Excel<br>für die Mietzinse?'},
 {k:'Mit Gestorent',h:'QR-Rechnungen<br>mit einem Klick',s:'Bereit für Ihre Mieter'},
 {k:'Mit Gestorent',h:'Zahlungen<br>abgeglichen',s:'Ihre camt-Bankauszüge automatisch gelesen'},
 {k:'Mit Gestorent',h:'Nebenkosten&shy;abrechnung',s:'Nach Schweizer Mietrecht'},
 {k:'Gratis testen, ohne Kreditkarte',h:'30 Tage<br>testen',s:'Danach: gratis für 1 Vermietung<br>CHF 25.– / Monat bis 10 Vermietungen',u:'gestorent.ch/de'}]};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const [l,arr] of Object.entries(S)){arr.forEach(()=>{});for(let i=0;i<arr.length;i++){const t=arr[i];
await pg.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&display=swap" rel="stylesheet"><style>body{margin:0;width:1080px;height:1920px;background:#3D2410;color:#F1E8DB;font-family:Manrope,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 100px;box-sizing:border-box}
img{position:absolute;top:150px;left:100px;height:80px}.k{font-size:52px;color:#d08a5c;font-weight:700}h1{font-size:120px;line-height:1.05;margin:30px 0;font-weight:800;letter-spacing:-2px;hyphens:manual}.s{font-size:50px;color:#e6d6c6;line-height:1.35}.u{margin-top:60px;display:inline-block;background:#C4754A;color:#fff;font-size:60px;font-weight:800;padding:28px 56px;border-radius:999px;align-self:flex-start}</style></head><body><img src="${logo}"><div class="k">${t.k}</div><h1>${t.h}</h1>${t.s?`<div class="s">${t.s}</div>`:''}${t.u?`<div class="u">${t.u}</div>`:''}</body></html>`,{waitUntil:'networkidle'});
await pg.screenshot({path:`v-${l}-${i}.png`});}}await b.close();})();
