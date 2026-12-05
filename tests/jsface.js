// stdin: JSON {w,h,rgba(base64),pts}; stdout: raw Float32 bytes of alignCrop output
const fm=require('../webapp/facemath.js');
let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{
  const j=JSON.parse(s);const rgba=new Uint8ClampedArray(Buffer.from(j.rgba,'base64'));
  const out=fm.alignCrop(rgba,j.w,j.h,j.pts,112);
  process.stdout.write(Buffer.from(out.buffer,out.byteOffset,out.byteLength));
});
