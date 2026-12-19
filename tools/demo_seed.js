  /* ---------- بيانات نسخة العرض (وهمية) ---------- */
  function demoSeed() {
    let rs = 7;
    const rnd = () => ((rs = (rs * 16807) % 2147483647) / 2147483647);
    const pick = a => a[Math.floor(rnd() * a.length)];
    const NAMES = ['عبدالله الراشد', 'محمد السالم', 'يوسف الحربي', 'خالد العتيبي', 'عمر الشهري', 'سلمان القحطاني', 'فيصل الدوسري', 'أنس الغامدي',
      'إبراهيم الزهراني', 'حمزة المطيري', 'معاذ العنزي', 'سعد الشمري', 'ياسر البلوي', 'بدر الجهني', 'زياد الحازمي', 'نواف السبيعي',
      'عبدالرحمن اليامي', 'تركي الرويلي', 'مالك الصاعدي', 'ريان النفيعي', 'هشام العسيري', 'طلال الخالدي', 'مشعل الفيفي', 'سامي الهاجري'];
    const t0 = addD(sunday(new Date()), -7 * 8);
    S.cfg = norm({
      title: 'حلقات جامع الهدى',
      terms: [{ id: 't1', name: 'الفصل الأول (تجريبي)', start: iso(t0), weeks: 16 }],
      cur: 't1',
      batches: [{ id: 'h1', name: 'حلقة الفجر' }, { id: 'h2', name: 'حلقة النور' }, { id: 'h3', name: 'حلقة البيان' }],
      programs: [{ id: 'halaqa', name: 'الحلقة', days: [0, 1, 2, 3], tasmee: true }]
    });
    ui.term = null;
    S.students = NAMES.map((n, i) => ({ id: 'd' + (i + 1), name: n, b: ['h1', 'h2', 'h3'][i % 3] }));
    S.all = {};
    S.bonus = [];
    S.plans = {};
    const starts = [{ dir: 'up', s: 114 }, { dir: 'up', s: 105 }, { dir: 'up', s: 93 }, { dir: 'up', s: 87 }, { dir: 'down', s: 2 }, { dir: 'down', s: 18 }, { dir: 'down', s: 36 }];
    S.students.forEach((st, i) => {
      const o = starts[i % starts.length];
      const pl = { sid: st.id, start: iso(t0), dir: o.dir, s: o.s, a: 1, n: [3, 4, 5, 6][i % 4], mode: 'fixed' };
      if (i % 4 === 1) pl.rv = { start: iso(t0), dir: o.dir, s: o.dir === 'up' ? 114 : 1, a: 1, n: 10, mode: 'fixed' };
      S.plans[st.id] = pl;
    });
    PCACHE.ver = (PCACHE.ver || 0) + 1;
    const today = iso(today0()),
      T0 = parse(S.cfg.terms[0].start);
    const wk = d => {
      const n = Math.floor((d - T0) / 864e5 / 7) + 1,
        w = S.all[wid(n)] || (S.all[wid(n)] = { term: 't1', rec: {}, tas: {}, hz: {}, notes: {} });
      return w;
    };
    const rngOf = A => {
      const lo = Math.min(A[0], A[1]),
        hi = Math.max(A[0], A[1]),
        a = sa(lo),
        b = sa(hi);
      return [a[0], a[1], b[0], b[1]];
    };
    S.students.forEach((st, i) => {
      const segs = planSegs(st, 0).filter(x => x.iso < today && x.A),
        rv = planSegs(st, 0, true).filter(x => x.iso < today && x.A);
      const weak = i % 6 === 5;
      segs.forEach(seg => {
        const w = wk(seg.d),
          key = 'halaqa@' + seg.d.getDay();
        const r = rnd(),
          stt = r < (weak ? 0.22 : 0.05) ? 'a' : r < (weak ? 0.32 : 0.1) ? 'e' : r < 0.18 ? 'l' : 'p';
        (w.rec[key] = w.rec[key] || {})[st.id] = stt;
        if (stt === 'a' || stt === 'e') return;
        const ok = rnd() > (weak ? 0.3 : 0.08);
        (w.tas[key] = w.tas[key] || {})[st.id] = ok ? 'y' : 'n';
        if (!ok) return;
        const v = { n: rngOf(seg.A), ng: pick(['5', '5', '4', '4', '3']) };
        const rs2 = rv.find(x => x.iso === seg.iso);
        if (rs2) {
          v.r = rngOf(rs2.A);
          v.rg = pick(['5', '4', '4', '3']);
        }
        (w.hz[key] = w.hz[key] || {})[st.id] = v;
      });
    });
    const any = Object.values(S.all)[1];
    if (any) {
      const k = Object.keys(any.rec)[0];
      if (k) (any.notes[k] = any.notes[k] || {})['d3'] = 'مراجعة ممتازة';
    }
    S.bonus = [
      { id: 'bn1', sid: 'd2', pts: 10, reason: 'ختم جزء عمّ', week: 4, key: '', term: 't1', date: iso(addD(t0, 24)) },
      { id: 'bn2', sid: 'd7', pts: 5, reason: 'المحافظة على الحضور', week: 6, key: '', term: 't1', date: iso(addD(t0, 38)) }
    ];
    S.log = [];
  }
