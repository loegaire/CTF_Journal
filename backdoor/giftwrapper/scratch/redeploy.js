// Rewrite chained /drop chunks into EXISTING tokens.
// usage: node redeploy.js <codefile> <token1,token2,...>
const fs = require('fs');
const BASE = 'http://136.71.2.216:6012';
const CHUNK = 3000;

async function dropWrite(tok, body) {
  const r = await fetch(BASE + '/drop?t=' + encodeURIComponent(tok), { method: 'POST', body });
  if (!r.ok) throw new Error('drop write ' + r.status + ' ' + tok);
  return await r.text();
}

(async () => {
  const code = fs.readFileSync(process.argv[2], 'utf8');
  const tokens = process.argv[3].split(',');
  const parts = [];
  for (let i = 0; i < code.length; i += CHUNK) parts.push(code.slice(i, i + CHUNK));
  if (parts.length > tokens.length) throw new Error('not enough tokens: ' + parts.length + ' > ' + tokens.length);
  for (let i = 0; i < parts.length; i++) {
    let chunk = 'window.__SRC__=(window.__SRC__||"")+' + JSON.stringify(parts[i]) + ';';
    if (i + 1 < parts.length) chunk += 'fetch("/drop?t=' + tokens[i + 1] + '").then(function(r){return r.text()}).then(eval);';
    else chunk += 'eval(window.__SRC__);';
    await dropWrite(tokens[i], chunk);
    console.log('wrote', tokens[i], chunk.length);
  }
})().catch((e) => { console.error(e); process.exit(1); });
