// The papers of the itemized-quote reel, as pictures: node scripts/film/quote_papers.mjs
import { createRequire } from "module";
import { fileURLToPath } from "url";
import path from "path";
import fs from "fs";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const b64 = (p) => fs.readFileSync(path.join(root, p)).toString("base64");
const css = `<style>@font-face{font-family:A;src:url(data:font/ttf;base64,${b64("public/fonts/Alexandria-Variable.ttf")});font-weight:100 900}
*{box-sizing:border-box;margin:0}body{width:1240px;height:1754px;font-family:A;direction:rtl;background:#fbf9f4;color:#16233c;padding:100px 90px}
table{width:100%;border-collapse:collapse;margin-top:44px}th{background:#0b3468;color:#fff;font-weight:700;font-size:36px;padding:20px 8px}td{border-bottom:3px solid #cfd6e0;font-size:36px;font-weight:600;padding:0 8px;height:190px;text-align:center}
td:first-child{font-size:46px;font-weight:800;text-align:right;padding-right:20px}th:first-child{text-align:right;padding-right:20px}.q{font-size:50px;font-weight:800;color:#0b3468;white-space:nowrap}.s{font-size:31px;color:#4a5770;line-height:1.5}
</style>`;
const one = `<h1 style="font-size:92px;font-weight:800;text-align:center;margin-top:90px">عرض سعر</h1><div style="height:5px;background:#16233c;margin:60px 0 240px"></div>
<div style="font-size:88px;font-weight:700;text-align:center;line-height:1.7">تشطيب الشقة كاملة</div><div style="border-bottom:7px dotted #8a94a6;margin:34px 40px"></div>`;
const rows = [["محارة", "٢٤٠ م²"], ["كهربا", "٦٢ نقطة"], ["سباكة", "١٤ نقطة"], ["سيراميك", "٩٥ م²"], ["دهان", "٣١٠ م²"]];
const full = `<div style="display:flex;justify-content:space-between;align-items:center"><div style="font-size:80px;font-weight:800">مقايسة</div><img src="data:image/png;base64,${b64("public/brand/logo-color.png")}" style="height:130px"></div>
<div style="font-size:32px;color:#4a5770;margin-top:10px">مثال للشكل، والأرقام بتتحدد بعد المعاينة</div>
<table><tr><th>البند</th><th>الكمية</th><th>الخامة</th><th>المصنعية</th></tr>${rows.map(([a, q]) => `<tr><td>${a}</td><td class="q">${q}</td><td class="s">الماركة<br>والموديل</td><td class="s">بند<br>لوحده</td></tr>`).join("")}</table>
<div style="display:flex;justify-content:space-between;margin-top:70px;font-size:34px;font-weight:600"><span>المهندس: ................</span><span>العميل: ................</span></div>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1240, height: 1754 } });
for (const [n, h] of [["one", one], ["full", full]]) {
  await p.setContent(css + h); await p.evaluate(() => document.fonts.ready);
  console.log(n, await p.evaluate(() => [document.body.scrollHeight, ...[...document.querySelectorAll("tr")].map((r) => Math.round(r.getBoundingClientRect().top + r.getBoundingClientRect().height / 2))]));
  await p.screenshot({ path: path.join(root, `public/film/quote/${n}.png`) });
}
await b.close();
