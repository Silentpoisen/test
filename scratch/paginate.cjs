const { chromium } = require('playwright');
const fs = require('fs');

const BUDGET = 955;   // px content box (170x255mm @96dpi ~= 963px)
const GAP = 12;       // px inter-block margin
const HEADER_LEFT = 'Trajectories of a Fracturing World · 2026–2035';

(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 900, height: 1400 }, deviceScaleFactor: 1 });
  await page.goto('file:///home/user/test/scratch/content.html', { waitUntil: 'networkidle' });

  const data = await page.evaluate(() => {
    const style = document.querySelector('style').outerHTML;
    const cover = document.querySelector('.page.cover').outerHTML;
    const blks = [...document.querySelectorAll('#flow > .blk')].map(el => ({
      html: el.outerHTML,
      h: Math.ceil(el.getBoundingClientRect().height),
      brk: el.dataset.brk === 'page',
      hdr: el.dataset.hdr || '',
    }));
    return { style, cover, blks };
  });

  // report tall blocks
  const tall = data.blks.filter(x => x.h > BUDGET);
  if (tall.length) console.log('WARN tall blocks:', tall.map(x => `${x.h}px [${x.hdr}]`).join(', '));

  // greedy pack
  const pages = [];
  let cur = [], curH = 0;
  const flush = () => { if (cur.length) { pages.push(cur); cur = []; curH = 0; } };
  for (const blk of data.blks) {
    if (blk.brk) flush();
    const add = blk.h + (cur.length ? GAP : 0);
    if (cur.length && curH + add > BUDGET) flush();
    cur.push(blk); curH += (cur.length > 1 ? GAP : 0) + blk.h;
  }
  flush();

  // assemble final html
  let out = `<meta charset="utf-8"><title>Trajectories of a Fracturing World, 2026-2035</title>\n${data.style}\n${data.cover}\n`;
  pages.forEach((pg, i) => {
    const hdr = pg[0].hdr;
    const num = String(i + 1).padStart(2, '0');
    out += `<div class="page"><div class="rh"><span>${HEADER_LEFT}</span><span>${hdr}</span></div>`
        +  `<div class="pageflow">${pg.map(x => x.html).join('')}</div>`
        +  `<div class="pf"><span>Foresight Council Report</span><span>${num}</span></div></div>\n`;
  });
  fs.writeFileSync('/home/user/test/scratch/report.html', out);
  console.log(`packed ${data.blks.length} blocks into ${pages.length} content pages (+ cover)`);

  // render PDF
  const p2 = await b.newPage();
  await p2.goto('file:///home/user/test/scratch/report.html', { waitUntil: 'networkidle' });
  await p2.emulateMedia({ media: 'print' });
  await p2.pdf({ path: '/home/user/test/scratch/report.pdf', format: 'A4', printBackground: true,
    margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  await b.close();
  console.log('report.pdf rendered');
})();
