const fs = require("fs");
const { PNG } = require("pngjs");
const jsQR = require("jsqr");
for (const f of ["84.png","84_x2.png","84_x3.png"]) {
  const png = PNG.sync.read(fs.readFileSync(f));
  const res = jsQR(new Uint8ClampedArray(png.data), png.width, png.height);
  console.log(f, res ? JSON.stringify(res.data) : null);
}
