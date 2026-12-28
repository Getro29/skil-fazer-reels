// Gera os quadros PNG transparentes da abertura com o Chrome da maquina (Node 22+, sem dependencias).
// uso: CHROME=caminho node gerar.mjs PASTA_SAIDA [escala=2] [fps=24] ["titulo=..&nome=..&x=.37&y=.37"] [pagina=abertura.html]
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os'; import { join } from 'node:path';
const [saida, escala = 2, fps = 24, busca = '', pagina = 'abertura.html'] = process.argv.slice(2);
const PORTA = 9391, perfil = mkdtempSync(join(tmpdir(), 'abertura-'));
mkdirSync(saida, { recursive: true });
const ch = spawn(process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--no-sandbox', '--allow-file-access-from-files', `--remote-debugging-port=${PORTA}`, `--user-data-dir=${perfil}`, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
const dorme = ms => new Promise(r => setTimeout(r, ms)); let cod = 0;
try {
  let abas; for (let i = 0; i < 40 && !abas; i++) { try { abas = await (await fetch(`http://127.0.0.1:${PORTA}/json`)).json(); } catch { await dorme(400); } }
  const ws = new WebSocket(abas.find(a => a.type === 'page').webSocketDebuggerUrl); await new Promise((o, n) => { ws.onopen = o; ws.onerror = n; });
  let id = 0; const fila = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); fila.get(m.id)?.(m); fila.delete(m.id); };
  const cmd = (method, params = {}) => new Promise((ok, no) => { fila.set(++id, m => m.error ? no(new Error(m.error.message)) : ok(m.result)); ws.send(JSON.stringify({ id, method, params })); });
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: +escala, mobile: false });
  await cmd('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  await cmd('Page.navigate', { url: new URL(pagina, import.meta.url).href + '?' + busca }); await dorme(1200);
  await cmd('Runtime.evaluate', { expression: 'window.pronto.then(()=>1)', awaitPromise: true });
  const fim = (await cmd('Runtime.evaluate', { expression: 'window.FIM||3.7' })).result.value, n = Math.round(fim * fps);
  for (let i = 0; i <= n; i++) {
    await cmd('Runtime.evaluate', { expression: `quadro(${i / fps});new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))`, awaitPromise: true });
    // o Chrome as vezes devolve um quadro vazio (piscada no video): exige duas capturas iguais
    let png, antes; for (let k = 0; ; k++) {
      png = Buffer.from((await cmd('Page.captureScreenshot', { format: 'png' })).data, 'base64');
      if (antes?.equals(png)) break;
      if (k > 12) throw new Error(`quadro ${i} instavel (${png.length} bytes)`);
      antes = png;
    }
    writeFileSync(join(saida, String(i).padStart(4, '0') + '.png'), png);
  }
  console.log(`${n + 1} quadros em ${saida}`); await cmd('Browser.close').catch(() => {});
} catch (e) { console.log('ERRO', e.message); cod = 1; } finally { ch.kill(); await dorme(500); try { rmSync(perfil, { recursive: true, force: true }); } catch {} }
process.exit(cod);
