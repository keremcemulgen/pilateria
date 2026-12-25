// v222 (Kerem 25.12, sigorta defteri fotoğrafı): Hocalar sayfasında hoca başına gün gün ders sayısı + toplam. Fotoğraftaki Mayıs 2026 satırı birebir.
const fs = require('fs'); const { JSDOM } = require('jsdom');
const html = fs.readFileSync(process.argv[2], 'utf-8');
const dom = new JSDOM(html, { runScripts: 'dangerously', url: 'https://localhost/p.html', pretendToBeVisual: true, beforeParse(w) {
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
  w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}) }); if (!w.structuredClone) w.structuredClone = o => JSON.parse(JSON.stringify(o));
  Object.defineProperty(w.navigator, 'serviceWorker', { value: { register: () => Promise.resolve({}), getRegistrations: () => Promise.resolve([]) }, configurable: true });
  w.__PL_DLG_AUTO__ = () => true; w.alert = () => {}; w.confirm = () => true; w.prompt = () => null; w.scrollTo = () => {}; w.print = () => { w.__printed = (w.document.getElementById('print-receipt') || {}).textContent || ''; };
} });
const w = dom.window, d = w.document; let pass = 0, fail = 0;
function t(n, c, x) { if (c) { pass++; console.log('  OK ', n); } else { fail++; console.log('  FAIL', n, x !== undefined ? '-> ' + String(x).slice(0, 300) : ''); } }
const DEFTER = '7 1 X 6 4 3 5 7 3 X 7 6 2 3 5 2 X 5 4 6 2 5 X X X X X X X X X'.split(' ');
setTimeout(() => { try {
  const L = []; let n = 0; const add = (date, st, h, x) => L.push(Object.assign({ id: 'l' + (++n), date, time: String(8 + (n % 12)).padStart(2, '0') + ':' + String(n % 60).padStart(2, '0'), status: st, instructorId: h, size: 1, memberIds: ['a'], groupId: '', packageMonth: date.slice(0, 7), durationMin: 45 }, x || {}));
  DEFTER.forEach((v, i) => { for (let k = 0; k < (+v || 0); k++) add('2026-05-' + String(i + 1).padStart(2, '0'), k % 4 === 3 ? 'missed' : 'completed', 'h1', k === 0 ? { packageMonth: '2026-04' } : {}); }); // sarkan paket: TARİH esas
  add('2026-05-03', 'cancelled', 'h1'); add('2026-05-10', 'planned', 'h1'); add('2026-06-01', 'completed', 'h1', { packageMonth: '2026-05' }); add('2026-05-04', 'completed', 'h2');
  w.__L = L;
  w.eval(`state.members = [{ id: 'a', name: 'AYSE', joinDate: '2026-01-01', monthly: {}, packages: [] }]; state.instructors = [{ id: 'h1', name: 'HOCA BIR' }, { id: 'h2', name: 'HOCA IKI' }, { id: 'h3', name: 'HOCA UC' }]; state.lessons = JSON.parse(JSON.stringify(window.__L)); state.payments = [];`);
  const s0 = w.eval('JSON.stringify([state.lessons, state.instructors])');
  w.eval("setInstructorMonth('2026-05'); renderInstructors();");
  const card = nm => [...d.querySelectorAll('#instructor-list > .card')].find(c => c.textContent.includes(nm)); const cells = nm => [...((card(nm) || d.createElement('i')).querySelectorAll('.puantaj222 [data-day]'))].map(x => x.textContent);
  const c1 = cells('HOCA BIR');
  t('31 gün + toplam', c1.length === 32, c1.length);
  t('defterdeki satırla BİREBİR (ders yok = X)', c1.slice(0, 31).join(' ') === DEFTER.join(' '), c1.join(' '));
  t('toplam 83 (defterdeki yekün)', c1[31] === '83', c1[31]);
  t('toplam = bordro saati (aynı kaynak)', w.eval("instructorPayrollForMonth('h1','2026-05').saat") === 83);
  t('defterin iki sayfası: 1–19 ve 20–31', [...((card('HOCA BIR') || d.createElement('i')).querySelectorAll('.pnt-g'))].map(g => g.querySelectorAll('[data-day]:not([data-day="toplam"])').length).join() === '19,12');
  t('işaretlenmemiş geçmiş ders uyarısı (1 ders)', /1 ders hâlâ "planlı"/.test(((card('HOCA BIR') || d).querySelector('.pnt-open222') || {}).textContent || ''));
  t('ikinci hoca yalnız kendi dersi', cells('HOCA IKI')[3] === '1' && cells('HOCA IKI')[31] === '1');
  t('hiç dersi olmayan hoca: toplam 0', cells('HOCA UC')[31] === '0');
  if (w.eval("typeof printPuantaj222") === 'function') w.eval("printPuantaj222('2026-05')");
  t('yazdır: dersi olan hocalar tek tabloda, toplamlarıyla', /Mayıs 2026 Puantaj/.test(w.__printed || '') && /HOCA BIR.*83/.test(w.__printed) && /HOCA IKI/.test(w.__printed) && !/HOCA UC/.test(w.__printed), w.__printed);
  const now = w.eval('currentMonth()'), today = w.eval('todayISO()'); w.eval(`setInstructorMonth('${now}'); renderInstructors();`); const c2 = cells('HOCA BIR'), td = +today.slice(8);
  t('içinde bulunulan ay: günü gelmemiş günler boş, geçenler X', c2.length >= 29 && c2.slice(0, td).every(x => x === 'X') && c2.slice(td, -1).every(x => x === ''), c2.join('|'));
  t('Şubat 28 gün', w.eval("typeof puantaj222 === 'function' && puantaj222('h1','2026-02').days.length") === 28);
  t('hiçbir kayıt değişmedi', w.eval('JSON.stringify([state.lessons, state.instructors])') === s0);
} catch (e) { fail++; console.log('TEST COKTU', e.stack); }
console.log(`\nSONUC: ${pass} gecti, ${fail} kaldi`); process.exit(fail ? 1 : 0); }, 700);
