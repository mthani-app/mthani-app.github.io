// اختبار قواعد Firestore لفصل الحلقات. يشتغل على المحاكي:
// npx firebase emulators:exec --project demo-mthani --only firestore "node --test tools/rules.test.mjs"
import { test, before, after } from 'node:test';
import { readFileSync } from 'node:fs';
import { initializeTestEnvironment, assertSucceeds, assertFails } from '@firebase/rules-unit-testing';
import { doc, getDoc, setDoc, updateDoc, deleteDoc, collection, getDocs, query, orderBy, limit } from 'firebase/firestore';

const A = 'admin@x.com', S = 'sup@x.com', T1 = 't1@x.com', T2 = 't2@x.com', T0 = 't0@x.com', V = 'v@x.com', N = 'n@x.com';
let env;
const ctx = (em, uid) => env.authenticatedContext(uid || em.split('@')[0], { email: em, email_verified: true }).firestore();
const seed = async (migrated) => {
  await env.clearFirestore();
  await env.withSecurityRulesDisabled(async c => {
    const d = c.firestore();
    await setDoc(doc(d, 'meta/access'), { admins: [A], sups: [S], editors: [T1, T2, T0], viewers: [V], names: {}, hal: { [T1]: ['h1'], [T2]: ['h2'], [V]: ['h1'] } });
    await setDoc(doc(d, 'app/config'), { batches: [{ id: 'h1' }, { id: 'h2' }] });
    await setDoc(doc(d, 'app/students'), { list: [{ id: 's1', b: 'h1' }, { id: 's2', b: 'h2' }] });
    await setDoc(doc(d, 'weeks/w1'), { rec: { k: { s1: 'p', s2: 'a' } } });
    await setDoc(doc(d, 'plans/s2'), { s: 1 });
    await setDoc(doc(d, 'plans/_cfg'), { tN: {} });
    await setDoc(doc(d, 'log/2026-01-01'), { d: '2026-01-01', items: [{ x: 'حذف خالد' }] });
    for (const b of ['h1', 'h2', '_x']) {
      await setDoc(doc(d, `bt/${b}/app/students`), { list: [{ id: 's-' + b, b }] });
      await setDoc(doc(d, `bt/${b}/weeks/w1`), { rec: { k: { ['s-' + b]: 'p' } } });
      await setDoc(doc(d, `bt/${b}/plans/s-${b}`), { s: 1 });
    }
    await setDoc(doc(d, 'wks/w1'), { holiday: false });
    await setDoc(doc(d, 'log/2026-01-01_t2'), { d: '2026-01-01', uid: 't2', items: [] });
    if (migrated) await setDoc(doc(d, 'app/shard'), { v: 1 });
  });
};

before(async () => {
  env = await initializeTestEnvironment({ projectId: 'demo-mthani', firestore: { rules: readFileSync('firestore.rules', 'utf8') } });
});
after(async () => { await env.cleanup(); });

test('قبل الفصل: المعلم يقرأ القديم مثل قبل (التوافق)', async () => {
  await seed(false);
  const t = ctx(T1);
  await assertSucceeds(getDoc(doc(t, 'app/students')));
  await assertSucceeds(getDocs(collection(t, 'weeks')));
  await assertSucceeds(getDocs(collection(t, 'plans')));
  await assertSucceeds(setDoc(doc(t, 'app/students'), { list: [] }));
  await assertFails(setDoc(doc(t, 'app/shard'), { v: 1 }));
  await assertSucceeds(setDoc(doc(ctx(A), 'bt/h1/app/students'), { list: [] }));
  await assertSucceeds(setDoc(doc(ctx(A), 'app/shard'), { v: 1 }));
});

test('بعد الفصل: المعلم ما يقرأ القديم أبداً', async () => {
  await seed(true);
  const t = ctx(T1);
  for (const p of ['app/students', 'app/bonus', 'app/cases', 'app/trash', 'weeks/w1', 'plans/s2', 'log/2026-01-01', 'backups/_index'])
    await assertFails(getDoc(doc(t, p)));
  await assertFails(getDocs(collection(t, 'weeks')));
  await assertFails(getDocs(collection(t, 'plans')));
  await assertFails(getDocs(query(collection(t, 'log'), orderBy('d', 'desc'), limit(14))));
  await assertFails(setDoc(doc(t, 'app/students'), { list: [] }));
  await assertFails(setDoc(doc(t, 'weeks/w1'), { rec: {} }));
  await assertFails(deleteDoc(doc(t, 'app/shard')));
  await assertSucceeds(getDoc(doc(t, 'app/config')));
  await assertSucceeds(getDoc(doc(t, 'app/shard')));
  await assertSucceeds(getDoc(doc(t, 'plans/_cfg')));
});

test('بعد الفصل: المعلم يقرأ ويكتب حلقته فقط', async () => {
  await seed(true);
  const t = ctx(T1);
  await assertSucceeds(getDoc(doc(t, 'bt/h1/app/students')));
  await assertSucceeds(getDocs(collection(t, 'bt/h1/weeks')));
  await assertSucceeds(getDocs(collection(t, 'bt/h1/plans')));
  await assertSucceeds(setDoc(doc(t, 'bt/h1/app/students'), { list: [{ id: 'new', b: 'h1' }] }));
  await assertSucceeds(updateDoc(doc(t, 'bt/h1/weeks/w1'), { 'rec.k.s-h1': 'l' }));
  for (const b of ['h2', '_x']) {
    await assertFails(getDoc(doc(t, `bt/${b}/app/students`)));
    await assertFails(getDoc(doc(t, `bt/${b}/app/bonus`)));
    await assertFails(getDocs(collection(t, `bt/${b}/weeks`)));
    await assertFails(getDoc(doc(t, `bt/${b}/weeks/w1`)));
    await assertFails(getDocs(collection(t, `bt/${b}/plans`)));
    await assertFails(setDoc(doc(t, `bt/${b}/app/students`), { list: [] }));
    await assertFails(setDoc(doc(t, `bt/${b}/weeks/w9`), { rec: {} }));
  }
  await assertFails(setDoc(doc(t, 'bt/h1/plans/s-h1'), { s: 2 }));
});

test('الأسبوع المشترك ما يقبل بيانات طلاب', async () => {
  await seed(true);
  const t = ctx(T1);
  await assertSucceeds(getDocs(collection(t, 'wks')));
  await assertFails(updateDoc(doc(t, 'wks/w1'), { holiday: true }));
  await assertFails(updateDoc(doc(t, 'wks/w1'), { 'cancel.k': true }));
  await assertSucceeds(updateDoc(doc(t, 'wks/w1'), { 'snote.k': 'ملاحظة', open: 1 }));
  await assertFails(setDoc(doc(t, 'wks/w3'), { holiday: true }));
  await assertSucceeds(setDoc(doc(t, 'wks/w4'), { term: 't1', snote: {} }));
  await assertSucceeds(updateDoc(doc(ctx(S), 'wks/w1'), { holiday: true }));
  await assertFails(updateDoc(doc(t, 'wks/w1'), { 'rec.k.s1': 'p' }));
  await assertFails(setDoc(doc(t, 'wks/w2'), { notes: { k: { s1: 'x' } } }));
  await assertFails(getDocs(collection(ctx(N), 'wks')));
});

test('السجل: كل معلم مستنده فقط', async () => {
  await seed(true);
  const t = ctx(T1, 't1');
  await assertSucceeds(getDoc(doc(t, 'log/2026-01-02_t1')));
  await assertSucceeds(setDoc(doc(t, 'log/2026-01-02_t1'), { d: '2026-01-02', uid: 't1', items: [] }));
  await assertSucceeds(getDoc(doc(t, 'log/2026-01-02_t1')));
  await assertFails(getDoc(doc(t, 'log/2026-01-01_t2')));
  await assertFails(setDoc(doc(t, 'log/2026-01-01_t2'), { d: '2026-01-01', uid: 't2', items: [] }));
  await assertFails(setDoc(doc(t, 'log/2026-01-01_t2'), { d: '2026-01-01', uid: 't1', items: [] }));
  await assertSucceeds(getDocs(query(collection(ctx(A), 'log'), orderBy('d', 'desc'), limit(60))));
});

test('المدير والمشرف يشوفون كل الحلقات، والاطلاع بحلقته فقط', async () => {
  await seed(true);
  for (const u of [A, S]) {
    const c = ctx(u);
    for (const b of ['h1', 'h2', '_x']) await assertSucceeds(getDocs(collection(c, `bt/${b}/weeks`)));
    await assertSucceeds(getDoc(doc(c, 'app/students')));
    await assertSucceeds(setDoc(doc(c, 'bt/h2/plans/s2'), { s: 3 }));
  }
  await assertFails(setDoc(doc(ctx(S), 'app/shard'), { v: 2 }));
  const v = ctx(V);
  await assertSucceeds(getDoc(doc(v, 'bt/h1/app/students')));
  await assertFails(getDoc(doc(v, 'bt/h2/app/students')));
  await assertFails(setDoc(doc(v, 'bt/h1/app/students'), { list: [] }));
  // المعلم بدون حلقة ما يشوف شي
  await assertFails(getDoc(doc(ctx(T0), 'bt/h2/app/students')));
  await assertFails(getDoc(doc(ctx(T0), 'bt/h1/app/students')));
  await assertFails(getDoc(doc(ctx(N), 'bt/h1/app/students')));
  await assertFails(getDoc(doc(env.unauthenticatedContext().firestore(), 'bt/h1/app/students')));
});

test('تغيير حلقة المعلم ينفّذ فوراً', async () => {
  await seed(true);
  const t = ctx(T1);
  await assertSucceeds(getDoc(doc(t, 'bt/h1/app/students')));
  await env.withSecurityRulesDisabled(async c => { const r = doc(c.firestore(), 'meta/access'); const a = (await getDoc(r)).data(); a.hal[T1] = ['h2']; await setDoc(r, a); });
  await assertFails(getDoc(doc(t, 'bt/h1/app/students')));
  await assertSucceeds(getDoc(doc(t, 'bt/h2/app/students')));
});

test('الإعدادات العامة للمدير والمشرف فقط', async () => {
  await seed(true);
  await assertFails(setDoc(doc(ctx(T1), 'app/config'), { batches: [] }));
  await assertFails(setDoc(doc(ctx(T1), 'app/brand'), {}));
  await assertSucceeds(getDoc(doc(ctx(T1), 'app/config')));
  await assertSucceeds(setDoc(doc(ctx(S), 'app/config'), { batches: [{ id: 'h1' }] }));
  await assertSucceeds(setDoc(doc(ctx(A), 'app/config'), { batches: [{ id: 'h1' }] }));
});

test('الانضمام بدعوة: الحلقة تجي من الدعوة فقط', async () => {
  await seed(true);
  await env.withSecurityRulesDisabled(async c => {
    await setDoc(doc(c.firestore(), 'invites/inv1'), { role: 'editors', b: 'h1', exp: Date.now() + 864e5 });
    await setDoc(doc(c.firestore(), 'invites/inv2'), { role: 'editors', exp: Date.now() + 864e5 });
  });
  const join = (em, inv, hal) => {
    const d = ctx(em);
    return env.withSecurityRulesDisabled(async c => (await getDoc(doc(c.firestore(), 'meta/access'))).data()).then(a => {
      a.editors = [...a.editors, em]; a.names = { ...(a.names || {}), [em]: 'x' }; a.lastInv = inv;
      if (hal) a.hal = { ...a.hal, [em]: hal };
      return setDoc(doc(d, 'meta/access'), a);
    });
  };
  await assertFails(join('new1@x.com', 'inv1', ['h2']));
  await assertFails(join('new1@x.com', 'inv2', ['h1']));
  await assertSucceeds(join('new1@x.com', 'inv1', ['h1']));
  await assertSucceeds(getDoc(doc(ctx('new1@x.com'), 'bt/h1/app/students')));
  await assertFails(getDoc(doc(ctx('new1@x.com'), 'bt/h2/app/students')));
  await assertSucceeds(join('new2@x.com', 'inv2'));
  await assertFails(getDoc(doc(ctx('new2@x.com'), 'bt/h1/app/students')));
});
