"""يشغّل اختبارات المتصفح كلها على index.html في جذر المستودع.
يفشل إذا طلع اختبار بخطأ، أو طبع FAIL، أو ظهرت أخطاء جافاسكربت في errs."""
import os, re, socket, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = ['t60', 't61', 't62', 't70_plan_edge', 't71_roles_ui', 't72_sw', 't73_timezones', 't75_backup',
         't76_xss', 't77_install_btn', 't78_install_event', 't79_phone_login', 't80_shard', 't81_review_plan', 't82_fields', 't83_plan_cases', 't84_click_all', 't85_save_retry', 't87_exports', 't88_slow_net', 't89_transfer', 't90_cert', 't91_course', 't92_exam', 't93_portal_move', 't94_ring', 't95_installed', 't96_newterm', 't97_nested', 't98_audit', 't99_exam', 't100_plans', 't101_points']

def up(port):
    with socket.socket() as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

servers = []
for port in (8769, 8770):
    if not up(port):
        servers.append(subprocess.Popen([sys.executable, '-m', 'http.server', str(port)], cwd=ROOT,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
time.sleep(1)
bad = []
try:
    for t in sys.argv[1:] or TESTS:
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', t + '.py')], cwd='/tmp',
                           capture_output=True, text=True, timeout=1800)
        out = r.stdout + r.stderr
        errs = [m for m in re.findall(r"errs (\[.*?\])\s*$", out, re.M) if m != '[]']
        failed = r.returncode != 0 or re.search(r'^FAIL ', out, re.M) or errs or 'xss flag 1' in out or re.search(r'portal xss [1-9]', out)
        print(('FAIL ' if failed else 'ok   ') + t)
        if failed:
            bad.append(t); print(out[-3000:])
finally:
    for s in servers:
        s.terminate()
print('ALL OK' if not bad else 'FAILED: ' + ', '.join(bad))
sys.exit(1 if bad else 0)
