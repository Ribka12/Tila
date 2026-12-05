// Extracts dhashFromPixels from webapp/index.html and hashes raw RGBA read from stdin (72x64).
const fs=require('fs');
const html=fs.readFileSync(__dirname+'/../webapp/index.html','utf8');
const m=html.match(/const W=72,H=64;[\s\S]*?\nasync function hashFile/);
const src=m[0].replace(/\nasync function hashFile$/,'');
const fn=new Function(src+'; return dhashFromPixels;')();
const buf=fs.readFileSync(0);
console.log(fn(new Uint8ClampedArray(buf)));
