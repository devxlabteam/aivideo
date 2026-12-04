// Deterministic HTML->frames capture via Chrome DevTools Protocol (stdlib only).
// Usage: node capture.mjs <file.html> <outDir> [fps] [W] [H]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { setTimeout as sleep } from 'node:timers/promises';

const [,, FILE, OUT, FPS='30', W='1080', H='1920', START_F, END_F] = process.argv;
const fps = +FPS, width = +W, height = +H;
const rangeMode = START_F !== undefined;
const PORT = 9333;
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

if (!rangeMode) rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });

const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`,
  `--window-size=${width},${height}`, '--hide-scrollbars',
  '--no-first-run', '--no-default-browser-check', '--disable-gpu',
  '--force-device-scale-factor=1', '--user-data-dir=/tmp/cdp-cap-profile',
  'about:blank'
], { stdio: 'ignore' });

async function wsURL(){
  for (let i=0;i<50;i++){
    try{ const r=await fetch(`http://127.0.0.1:${PORT}/json/version`); const j=await r.json();
      return j.webSocketDebuggerUrl; }catch{ await sleep(200); }
  }
  throw new Error('Chrome no levantó el debugger');
}

const url = await wsURL();
const ws = new WebSocket(url);
await new Promise(res=>ws.addEventListener('open',res,{once:true}));

let msgId=0; const pending=new Map();
function send(method, params={}, sessionId){
  const id=++msgId;
  ws.send(JSON.stringify({id,method,params,sessionId}));
  return new Promise((resolve,reject)=>pending.set(id,{resolve,reject}));
}
ws.addEventListener('message',ev=>{
  const m=JSON.parse(ev.data);
  if(m.id && pending.has(m.id)){ const p=pending.get(m.id); pending.delete(m.id);
    m.error ? p.reject(new Error(m.error.message)) : p.resolve(m.result); }
});

// attach to a fresh page (flatten -> sessionId)
const {targetId}=await send('Target.createTarget',{url:'about:blank'});
const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
const S=(method,params)=>send(method,params,sessionId);

await S('Page.enable'); await S('Runtime.enable');
await S('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});

await S('Page.navigate',{url:`file://${FILE}?render=1`});
// wait until ready
for(let i=0;i<200;i++){
  const r=await S('Runtime.evaluate',{expression:'!!(window.__ready && document.fonts && document.fonts.status==="loaded")',returnByValue:true});
  if(r.result.value) break; await sleep(100);
}
await sleep(300); // fonts/layout settle

const dur=(await S('Runtime.evaluate',{expression:'window.__dur()',returnByValue:true})).result.value;
const total=Math.ceil(dur*fps);
const startF = rangeMode ? +START_F : 0;
const endF = (END_F !== undefined) ? +END_F : total-1;
console.log(`dur=${dur.toFixed(2)}s  frames=${total} @${fps}fps  ${width}x${height}  range=[${startF},${endF}]`);

for(let f=startF; f<=endF; f++){
  const t=f/fps;
  await S('Runtime.evaluate',{expression:`window.__seek(${t})`,returnByValue:true});
  const {data}=await S('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
  writeFileSync(`${OUT}/f_${String(f).padStart(5,'0')}.png`, Buffer.from(data,'base64'));
  if(f%30===0) process.stdout.write(`\r  frame ${f}/${total}`);
}
process.stdout.write(`\r  frame ${total}/${total}\n`);

ws.close(); chrome.kill('SIGTERM');
console.log('listo:', OUT);
process.exit(0);
