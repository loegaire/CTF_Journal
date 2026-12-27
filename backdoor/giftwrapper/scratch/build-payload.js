const fs = require('fs');
const path = require('path');
const cfg = JSON.parse(process.argv[2] || '{}');
const lib = fs.readFileSync(path.join(__dirname, 'gw-oracle.js'), 'utf8');
const plan = fs.readFileSync(path.join(__dirname, 'plan.js'), 'utf8');
const out = 'window.__CFG__ = ' + JSON.stringify(cfg) + ';\n' + lib + '\n' + plan;
process.stdout.write(out);
