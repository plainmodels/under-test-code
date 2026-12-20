"""Draw the episode 6 thumbnail from the measured curve: python ep06/thumbnail.py"""
import base64, json, pathlib
from playwright.sync_api import sync_playwright
ep = pathlib.Path(__file__).resolve().parent
pts = json.loads((ep / "data.json").read_text())["runs"]["P_random"]
JS = r"""
([pts]) => {
  const W = 1280, H = 720, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#0d1117'; x.fillRect(0, 0, W, H);
  const g = x.createRadialGradient(900, 300, 60, 900, 360, 800); g.addColorStop(0, 'rgba(88,166,255,0.18)'); g.addColorStop(1, 'rgba(13,17,23,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  const X = (b) => 80 + (Math.log(b / 4096) / Math.log(377528320 / 4096)) * 1120, Y = (v) => 660 - (Math.log10(v) / Math.log10(200)) * 520;
  x.strokeStyle = '#58a6ff'; x.lineWidth = 12; x.lineJoin = 'round'; x.shadowColor = '#58a6ff'; x.shadowBlur = 24; x.beginPath(); pts.forEach(([b, v], i) => i ? x.lineTo(X(b), Y(v)) : x.moveTo(X(b), Y(v))); x.stroke(); x.shadowBlur = 0;
  x.textBaseline = 'alphabetic'; x.font = '800 60px "Noto Sans Mono"';
  [['1.4 ns', 90, 575, '#3fb950'], ['3.9 ns', 330, 500, '#58a6ff'], ['17 ns', 600, 350, '#f2cc60']].forEach(([t, xx, yy, col]) => { x.fillStyle = col; x.fillText(t, xx, yy); });
  x.fillStyle = '#ff6b6b'; x.shadowColor = '#ff6b6b'; x.shadowBlur = 30; x.font = '800 120px "Noto Sans Mono"'; x.fillText('95 ns', 800, 170); x.shadowBlur = 0;
  x.fillStyle = '#ffffff'; x.font = '800 86px "Noto Sans"'; x.fillText('SAME', 60, 120); x.fillText('INSTRUCTION', 60, 215);
  return c.toDataURL('image/png').split(',')[1];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True); p = b.new_page(); p.set_content("<html><body></body></html>")
    p.evaluate("Promise.all([document.fonts.load('800 100px \"Noto Sans\"'), document.fonts.load('800 100px \"Noto Sans Mono\"')])")
    out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS, [pts]))); b.close()
print("wrote", out)
