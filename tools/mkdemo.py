"""يبني نسخة العرض /demo/ من index.html: أسماء وبيانات وهمية تنحفظ في جهاز اللي يجرب بس،
بدون حسابات ولا اتصال بقاعدة البيانات، وبدون اسم الجامع ولا شعاره.
التشغيل من جذر المستودع: python3 tools/mkdemo.py"""
import os, re, shutil, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, 'demo')
os.makedirs(D, exist_ok=True)
s = open(os.path.join(R, 'index.html'), encoding='utf-8').read()

def rep(a, b, n=None):
    global s
    c = s.count(a)
    if c == 0 or (n is not None and c != n):
        raise SystemExit(f'mkdemo: النص ما انلقى كما المتوقع ({c}): {a[:70]}')
    s = s.replace(a, b)

NAME = 'حلقات جامع الهدى'
# 1) بدون حسابات ولا قاعدة بيانات: الموقع يشتغل بالوضع المحلي (التخزين في الجهاز)
s, k = re.subn(r"const FB = \{[^}]*\};", "const FB = null;", s, count=1)
assert k == 1, 'FB'
# 2) مفاتيح تخزين منفصلة عن الموقع الأصلي (نفس النطاق)
s = s.replace("'msh-", "'mshd-").replace('msh-attendance-v', 'mshd-attendance-v').replace('msh-tahdeer', 'mshd-tahdeer')
# 3) اسم وشعار وهمي بدل اسم الجامع وشعاره
s = s.replace('حلقات جامع محمد بن سلطان', NAME)
rep('<div class="brand hasmk"><img class="bmk" src="jms-mark-w.png" alt="">', '<div class="brand">')
rep("""const mk = HIDN() === 'wtd' ? '<img class="bmk" src="jms-mark-w.png" alt="">' : '';""", "const mk = '';")
rep("""'<img src="jms-logo.png" alt="" class="lt"><img src="jms-logo-w.png" alt="" class="dkl">'""", """'<img src="mathani-logo.svg" alt="" class="lt"><img src="mathani-logo-dark.svg" alt="" class="dkl">'""")
rep("(HIDN() === 'wtd' ? 'jms-logo-w.png' : '')", "''")
rep("(HIDN() === 'wtd' ? 'jms-logo.png' : '')", "''")
assert 'jms-' not in s and 'محمد بن سلطان' not in s
rep('<title>مثاني · ' + NAME + '</title>', '<title>مثاني · نسخة تجريبية</title>')
# 4) شريط النسخة التجريبية
BAR = ('<div class="demobar" style="background:#E3A72D;color:#1d1d1b;padding:8px 14px;text-align:center;font-size:15px;line-height:1.9">'
       'نسخة تجريبية بأسماء وهمية، والبيانات تنحفظ في جهازك بس. جرّب كل شي بحرية. '
       '<button type="button" style="font:inherit;font-weight:700;border:0;border-radius:9px;padding:3px 10px;background:#0F3D33;color:#fff;cursor:pointer" '
       'onclick="if(confirm(\'إرجاع كل البيانات التجريبية لوضعها الأصلي؟\')){try{Object.keys(localStorage).filter(function(k){return k.indexOf(\'mshd-\')===0&&k!==\'mshd-theme\'}).forEach(function(k){localStorage.removeItem(k)})}catch(e){}location.href=location.pathname}">'
       'إرجاع البيانات التجريبية</button></div>')
rep('<main id="main">', BAR + '<main id="main">', 1)
# 5) البيانات الوهمية
SEED_JS = open(os.path.join(R, 'tools', 'demo_seed.js'), encoding='utf-8').read()
rep('  function saInit() {', SEED_JS + '\n  function saInit() {', 1)
old = "      S.cfg = norm(clone(SEED_CFG));\n      S.students = SEED.slice();\n      S.all = clone(SEED_ALL);\n      S._ts = {};\n      lsSave();"
rep(old, "      demoSeed();\n      S._ts = {};\n      lsSave();", 1)
s = s.replace("localStorage.setItem('mshd-seedv', '4');", "localStorage.setItem('mshd-seedv', '9');")
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(s)

# الملفات المساعدة (بدون شعار الجامع)
ASSETS = ['mathani-wordmark-light.svg', 'mathani-wordmark.svg', 'mathani-logo.svg', 'mathani-logo-dark.svg', 'mathani-logo.png',
          'mathani-logo-dark.png', 'mathani-icon-192.png', 'mathani-icon-512.png', 'mathani-apple-touch-180.png', 'mathani-favicon-32.png', 'mathani-icon.svg']
for a in ASSETS:
    shutil.copy(os.path.join(R, a), os.path.join(D, a))
m = json.load(open(os.path.join(R, 'manifest.json'), encoding='utf-8'))
m['name'] = 'مثاني (نسخة تجريبية)'; m['short_name'] = 'مثاني تجريبي'
m.pop('related_applications', None)  # النسخة التجريبية تطبيق مستقل
json.dump(m, open(os.path.join(D, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
sw = open(os.path.join(R, 'sw.js'), encoding='utf-8').read()
ver = re.search(r'var C="mthani-v(\d+)"', sw).group(1)
core = ['./', './index.html', './manifest.json'] + ['./' + a for a in ASSETS]
open(os.path.join(D, 'sw.js'), 'w', encoding='utf-8').write(
    '/* مثاني (نسخة تجريبية): يفتح بدون إنترنت، ويجيب أحدث نسخة إذا توفر الإنترنت */\n'
    f'var C="mthani-demo-v{ver}";\nvar CORE={json.dumps(core, ensure_ascii=False)};\n'
    'self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return Promise.all(CORE.map(function(u){return c.add(u).catch(function(){});}));}).then(function(){return self.skipWaiting();}));});\n'
    'self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf("mthani-demo-")===0&&k!==C;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});\n'
    'self.addEventListener("fetch",function(e){var r=e.request;if(r.method!=="GET")return;var u=new URL(r.url);\n'
    ' var ok=u.origin===location.origin||/(cdnjs\\.cloudflare\\.com|fonts\\.googleapis\\.com|fonts\\.gstatic\\.com)$/.test(u.hostname);if(!ok)return;\n'
    ' e.respondWith(fetch(r).then(function(res){if(res&&(res.ok||res.type==="opaque")){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp);});}return res;}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match("./index.html");});}));});\n')
print('demo built')
