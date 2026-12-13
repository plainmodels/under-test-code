"""Draw the episode 5 thumbnail: python ep05/thumbnail.py"""
import base64, pathlib
from playwright.sync_api import sync_playwright
ep = pathlib.Path(__file__).resolve().parent
JS = r"""
() => {
  const W = 1280, H = 720, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#0d1117'; x.fillRect(0, 0, W, H);
  const g = x.createRadialGradient(900, 360, 60, 900, 360, 800); g.addColorStop(0, 'rgba(255,107,107,0.18)'); g.addColorStop(1, 'rgba(13,17,23,0)');
  x.fillStyle = g; x.fillRect(0, 0, W, H); x.textBaseline = 'alphabetic';
  const row = (label, n, y, col, big) => { x.fillStyle = '#ffffff'; x.font = '800 78px "Noto Sans", "Noto Sans Devanagari"'; x.textAlign = 'left'; x.fillText(label, 60, y);
    const cw = 19; for (let i = 0; i < n; i++) { x.fillStyle = col; x.beginPath(); x.roundRect(60 + i * cw, y + 30, cw - 5, 70, 5); x.fill(); }
    x.fillStyle = col; x.shadowColor = col; x.shadowBlur = big ? 30 : 0; x.font = '800 150px "Noto Sans"'; x.textAlign = 'right'; x.fillText(String(n), 1220, y + 60); x.shadowBlur = 0; };
  row('English', 7, 150, '#3fb950', false); row('हिन्दी', 48, 420, '#ff6b6b', true);
  x.textAlign = 'left'; x.fillStyle = '#58a6ff'; x.font = '700 56px "Noto Sans"'; x.fillText('same sentence · tokens', 60, 660);
  return c.toDataURL('image/png').split(',')[1];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True); p = b.new_page(); p.set_content("<html><body></body></html>")
    p.evaluate("Promise.all([document.fonts.load('800 100px \"Noto Sans\"'), document.fonts.load('800 100px \"Noto Sans Devanagari\"')])")
    out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
