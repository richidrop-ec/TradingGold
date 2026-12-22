// Exporta una ficha a PNG (1440 px, 2x) y a PDF A4 horizontal de UNA sola hoja.
// Uso: node exportar.js <ficha.html> <salida-sin-extensión>
// Requiere Playwright con Chromium. Si la ficha no cabe en una hoja ni a escala 0.6, avisa y sale con error.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [src, out] = process.argv.slice(2);
  if (!src || !out) { console.error('Uso: node exportar.js <ficha.html> <salida>'); process.exit(2); }
  let html = fs.readFileSync(src, 'utf8');
  if (!/<!doctype/i.test(html)) {
    html = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0">${html}</body></html>`;
  }
  const tmp = path.join(path.dirname(path.resolve(out)), '.ficha-export.html');
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  await p.goto('file://' + tmp);
  await p.waitForTimeout(800);
  const alto = await p.evaluate(() => document.documentElement.scrollHeight);
  await p.screenshot({ path: out + '.png', fullPage: true });
  console.log(`PNG: ${out}.png (alto ${alto}px; ${alto <= 900 ? 'cabe en una pantalla' : 'NO cabe en 1440x900: recorta texto'})`);
  await p.emulateMedia({ media: 'screen' });
  let ok = false;
  for (const scale of [0.8, 0.75, 0.7, 0.65, 0.6]) {
    const buf = await p.pdf({ format: 'A4', landscape: true, printBackground: true, scale,
      margin: { top: '8mm', bottom: '6mm', left: '8mm', right: '8mm' } });
    const hojas = (buf.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
    if (hojas === 1) { fs.writeFileSync(out + '.pdf', buf); console.log(`PDF: ${out}.pdf (1 hoja, escala ${scale})`); ok = true; break; }
  }
  fs.unlinkSync(tmp);
  await b.close();
  if (!ok) { console.error('La ficha no cabe en una hoja: recorta contenido.'); process.exit(1); }
})();
