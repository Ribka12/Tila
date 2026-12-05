/* On-device face template math. Mirrors OpenCV's FaceRecognizerSF.alignCrop so the phone's template is comparable
   with the templates the server makes (YuNet landmarks -> alignCrop -> SFace). Pure functions, tested in node. */
const SFACE_TEMPLATE = [[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]];

function similarityTransform(src, dst) {           // least-squares rotation+scale+shift, d = (a+bi)*s + t
  const n = src.length; let msx = 0, msy = 0, mdx = 0, mdy = 0;
  for (let i = 0; i < n; i++) { msx += src[i][0]; msy += src[i][1]; mdx += dst[i][0]; mdy += dst[i][1]; }
  msx /= n; msy /= n; mdx /= n; mdy /= n;
  let re = 0, im = 0, den = 0;
  for (let i = 0; i < n; i++) {
    const sx = src[i][0] - msx, sy = src[i][1] - msy, dx = dst[i][0] - mdx, dy = dst[i][1] - mdy;
    re += sx * dx + sy * dy; im += sx * dy - sy * dx; den += sx * sx + sy * sy;
  }
  const a = re / den, b = im / den;
  return { a, b, tx: mdx - (a * msx - b * msy), ty: mdy - (b * msx + a * msy) };
}

/* rgba: Uint8ClampedArray (w*h*4); pts: 5 [x,y] pixel points (image-left eye, image-right eye, nose, image-left mouth, image-right mouth).
   Returns Float32Array(3*size*size): NCHW, RGB planes, raw 0..255 values (what SFace expects after OpenCV's swapRB). */
function alignCrop(rgba, w, h, pts, size) {
  size = size || 112;
  const { a, b, tx, ty } = similarityTransform(pts, SFACE_TEMPLATE), den = a * a + b * b;
  const out = new Float32Array(3 * size * size);
  const px = (x, y, c) => (x < 0 || y < 0 || x >= w || y >= h) ? 0 : rgba[(y * w + x) * 4 + c];
  for (let v = 0; v < size; v++) for (let u = 0; u < size; u++) {
    const dx = u - tx, dy = v - ty;
    const sx = (dx * a + dy * b) / den, sy = (dy * a - dx * b) / den;
    const x0 = Math.floor(sx), y0 = Math.floor(sy), fx = sx - x0, fy = sy - y0;
    for (let c = 0; c < 3; c++) {
      out[c * size * size + v * size + u] =
        px(x0, y0, c) * (1 - fx) * (1 - fy) + px(x0 + 1, y0, c) * fx * (1 - fy) +
        px(x0, y0 + 1, c) * (1 - fx) * fy + px(x0 + 1, y0 + 1, c) * fx * fy;
    }
  }
  return out;
}

/* MediaPipe FaceLandmarker landmarks (normalised x,y) -> the 5 points. Sorted by x so left/right naming can't go wrong. */
function pick5(lm, w, h) {
  const P = i => [lm[i].x * w, lm[i].y * h];
  const mid = (i, j) => { const p = P(i), q = P(j); return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; };
  const eyes = [mid(33, 133), mid(362, 263)].sort((p, q) => p[0] - q[0]);
  const mouth = [P(61), P(291)].sort((p, q) => p[0] - q[0]);
  return [eyes[0], eyes[1], P(1), mouth[0], mouth[1]];
}

function floatsToBase64(f32) {                      // little-endian float32 bytes -> base64
  const bytes = new Uint8Array(f32.buffer, f32.byteOffset, f32.byteLength);
  let s = ""; for (let i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
  return btoa(s);
}

if (typeof module !== "undefined") module.exports = { SFACE_TEMPLATE, similarityTransform, alignCrop, pick5, floatsToBase64 };
