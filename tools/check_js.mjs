// يتأكد إن كل سكربت داخل index.html يتحلل بدون أخطاء
import fs from 'fs';
const s = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
let bad = 0, n = 0;
for (const m of s.matchAll(/<script>([\s\S]*?)<\/script>/g)) {
  n++;
  try { new Function(m[1]); } catch (e) { bad++; console.error('script', n, e.message); }
}
const sw = fs.readFileSync(new URL('../sw.js', import.meta.url), 'utf8');
try { new Function(sw); } catch (e) { bad++; console.error('sw.js', e.message); }
console.log(bad ? 'FAILED' : `ok: ${n} scripts + sw.js`);
process.exit(bad ? 1 : 0);
