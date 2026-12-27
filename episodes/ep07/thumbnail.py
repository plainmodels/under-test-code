"""Draw the episode 7 thumbnail from the measured timings: python ep07/thumbnail.py"""
import base64, json, pathlib
from playwright.sync_api import sync_playwright
ep = pathlib.Path(__file__).resolve().parent
L = json.loads((ep / "data.json").read_text())["levels"]["P"]
JS = r"""
([L]) => {
  const W = 1280, H = 720, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#0d1117'; x.fillRect(0, 0, W, H);
  const g = x.createRadialGradient(900, 360, 60, 900, 360, 800); g.addColorStop(0, 'rgba(255,107,107,0.16)'); g.addColorStop(1, 'rgba(13,17,23,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  const bar = (xx, v, col, lab) => { const h = (v / 4.5) * 470; x.fillStyle = col; x.shadowColor = col; x.shadowBlur = 20; x.beginPath(); x.roundRect(xx, 640 - h, 150, h, 12); x.fill(); x.shadowBlur = 0;
    x.font = '800 64px "Noto Sans Mono"'; x.textAlign = 'center'; x.fillText(v.toFixed(1), xx + 75, 620 - h); x.fillStyle = '#e6edf3'; x.font = '600 34px "Noto Sans"'; x.fillText(lab, xx + 75, 690); };
  bar(730, L.O0.random, '#ff6b6b', 'random'); bar(930, L.O0.sorted, '#3fb950', 'sorted');
  x.textAlign = 'left'; x.fillStyle = '#ffffff'; x.font = '800 110px "Noto Sans"'; x.fillText('SORTED', 56, 150); x.fillText('= FASTER?', 56, 270);
  x.fillStyle = '#f2cc60'; x.font = '700 60px "Noto Sans"'; x.fillText('only if the', 60, 420); x.fillText('branch survives', 60, 495);
  x.fillStyle = '#8b949e'; x.font = '600 30px "Noto Sans Mono"'; x.fillText('ns per number · optimiser off', 60, 600);
  return c.toDataURL('image/png').split(',')[1];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True); p = b.new_page(); p.set_content("<html><body></body></html>")
    p.evaluate("Promise.all([document.fonts.load('800 100px \"Noto Sans\"'), document.fonts.load('800 100px \"Noto Sans Mono\"')])")
    out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS, [L]))); b.close()
print("wrote", out)
