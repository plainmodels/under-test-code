"""Draw the episode 3 thumbnail from the measured scaling data: python ep03/thumbnail.py"""
import base64, json, pathlib
from playwright.sync_api import sync_playwright
ep = pathlib.Path(__file__).resolve().parent
d = json.loads((ep / "data.json").read_text())
curves = [[v / d["scaling"]["int"][0] for v in d["scaling"]["int"]], d["vec_repeat"]]
JS = r"""
([intc, vec]) => {
  const W = 1280, H = 720, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#0d1117'; x.fillRect(0, 0, W, H);
  const g = x.createRadialGradient(950, 330, 60, 950, 360, 760); g.addColorStop(0, 'rgba(88,166,255,0.18)'); g.addColorStop(1, 'rgba(13,17,23,0)');
  x.fillStyle = g; x.fillRect(0, 0, W, H);
  const px = 640, py = 90, pw = 560, ph = 540, X = (k) => px + ((k - 1) / 11) * pw, Y = (v) => py + ph - (v / 12) * ph;
  x.strokeStyle = '#8b949e'; x.lineWidth = 4; x.setLineDash([12, 12]); x.beginPath(); x.moveTo(X(1), Y(1)); x.lineTo(X(12), Y(12)); x.stroke(); x.setLineDash([]);
  const line = (pts, col) => { x.strokeStyle = col; x.lineWidth = 10; x.shadowColor = col; x.shadowBlur = 18; x.beginPath(); pts.forEach(([k, v], i) => i ? x.lineTo(X(k), Y(v)) : x.moveTo(X(k), Y(v))); x.stroke(); x.shadowBlur = 0;
    pts.forEach(([k, v]) => { x.beginPath(); x.arc(X(k), Y(v), 11, 0, 7); x.fillStyle = col; x.fill(); }); };
  line(intc.map((v, i) => [i + 1, v]), '#58a6ff'); line(vec.k.map((k, i) => [k, vec.mean[i] / vec.mean[0]]), '#ff6b6b');
  x.textBaseline = 'alphabetic'; x.fillStyle = '#ffffff'; x.font = '800 150px "Noto Sans"'; x.fillText('12', 56, 190);
  x.font = '800 92px "Noto Sans"'; x.fillText('THREADS', 56, 290);
  x.fillStyle = '#ff6b6b'; x.shadowColor = '#ff6b6b'; x.shadowBlur = 30; x.font = '800 150px "Noto Sans"'; x.fillText('3× work', 50, 470); x.shadowBlur = 0;
  x.fillStyle = '#58a6ff'; x.font = '700 54px "Noto Sans"'; x.fillText('P-cores vs E-cores,', 60, 580); x.fillText('measured.', 60, 646);
  x.fillStyle = '#8b949e'; x.font = '600 30px "Noto Sans Mono"'; x.fillText('if all 12 were equal', X(1.2), Y(11.2));
  return c.toDataURL('image/png').split(',')[1];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True); p = b.new_page(); p.set_content("<html><body></body></html>")
    p.evaluate("Promise.all([document.fonts.load('800 100px \"Noto Sans\"'), document.fonts.load('600 40px \"Noto Sans Mono\"')])")
    out = ep / "publish" / "thumbnail.png"; out.write_bytes(base64.b64decode(p.evaluate(JS, curves))); b.close()
print("wrote", out)
