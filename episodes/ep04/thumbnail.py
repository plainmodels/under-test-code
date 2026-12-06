"""Draw the episode 4 thumbnail: python ep04/thumbnail.py"""
import base64, pathlib
from playwright.sync_api import sync_playwright
ep = pathlib.Path(__file__).resolve().parent
JS = r"""
() => {
  const W = 1280, H = 720, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#0d1117'; x.fillRect(0, 0, W, H);
  const g = x.createRadialGradient(640, 300, 60, 640, 360, 800); g.addColorStop(0, 'rgba(255,107,107,0.22)'); g.addColorStop(1, 'rgba(13,17,23,0)');
  x.fillStyle = g; x.fillRect(0, 0, W, H);
  x.textBaseline = 'alphabetic'; x.textAlign = 'center';
  x.fillStyle = '#ffffff'; x.font = '800 84px "Noto Sans"'; x.fillText('ONE REGEX', W / 2, 130);
  x.fillStyle = '#ff6b6b'; x.shadowColor = '#ff6b6b'; x.shadowBlur = 36; x.font = '700 250px "Noto Sans Mono"'; x.fillText('.*.*=.*', W / 2, 400); x.shadowBlur = 0;
  x.fillStyle = '#ffffff'; x.font = '800 84px "Noto Sans"'; x.fillText('27-MINUTE OUTAGE', W / 2, 540);
  x.fillStyle = '#58a6ff'; x.font = '700 54px "Noto Sans"'; x.fillText('Cloudflare, 2019 · reproduced on a laptop', W / 2, 650);
  return c.toDataURL('image/png').split(',')[1];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True); p = b.new_page(); p.set_content("<html><body></body></html>")
    p.evaluate("Promise.all([document.fonts.load('800 100px \"Noto Sans\"'), document.fonts.load('700 100px \"Noto Sans Mono\"')])")
    out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS))); b.close()
print("wrote", out)
