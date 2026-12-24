// v219 (Kerem 24.12): "bazı üyelerin bir önceki ayda derslerinin sürdüğü yazılıyor bazılarınınki yazmıyor" + "aynı ayda 2. paket açıyoruz,
// bu koşulda da paket sürüyor yazmalı". Etiket kalan ders hakkına göre çıkar; 2. paket kayıtları (klon üye / ikiz grup) dahil. Yamasız v218'de FAIL etmeli.
// Takvimden bağımsız: aylar bugüne göre üretilir (AY = bu ay, PM = önceki ay).
const fs = require('fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync(process.argv[2], 'utf-8');
const dom = new JSDOM(html, { runScripts: 'dangerously', url: 'https://localhost/p.html', pretendToBeVisual: true,
  beforeParse(w) {
    w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
    w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}) });
    if (!w.structuredClone) w.structuredClone = o => JSON.parse(JSON.stringify(o));
    Object.defineProperty(w.navigator, 'serviceWorker', { value: { register: () => Promise.resolve({}), getRegistrations: () => Promise.resolve([]) }, configurable: true });
    w.__PL_DLG_AUTO__ = (o) => (o && o.input ? null : true); w.alert = () => {}; w.confirm = () => true; w.prompt = () => null; w.scrollTo = () => {};
  } });
const w = dom.window, d = w.document;
let pass = 0, fail = 0;
function t(n, c, x) { if (c) { pass++; console.log('  OK ', n); } else { fail++; console.log('  FAIL', n, x !== undefined ? '-> ' + String(x).slice(0, 400) : ''); } }

setTimeout(() => { try {
  w.eval("['renderCalendar','renderDashboard','renderGroups','refreshGroupDetailIfOpen','refreshMemberDetailIfOpen','__refreshUIInPlace'].forEach(function(fn){ window[fn] = function(){}; }); window.plToast = function(){};");
  const AY = w.eval('currentMonth()'), sh = (ay, n) => { const [y, m] = ay.split('-').map(Number); const x = new Date(y, m - 1 + n, 1); return x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0'); };
  const PM = sh(AY, -1), NX = sh(AY, 1), lbl = a => w.eval(`pkgMonthLabel('${a}')`), P = lbl(PM), A = lbl(AY);
  const EOM = w.eval(`addDaysISO('${NX}-01', -1)`); // ayın son günü (bugün ne olursa olsun geçmiş değil)
  const S = { L: [], M: [], G: [], P: [] };
  const mem = (id, name, months, x) => { const mo = {}; months.forEach(a => mo[a] = { enrolled: true }); S.M.push(Object.assign({ id, name, joinDate: '2026-01-01', defaultPackageId: 'p8', totalPrice: 4500, packages: [], monthly: mo }, x || {})); };
  let n = 0;
  const les = (o, pm, date, st, x) => S.L.push(Object.assign({ id: 'L' + (++n), date, time: '10:00', status: st, instructorId: 'h1', packageMonth: pm }, o, x || {}));
  const many = (o, pm, k, st) => { for (let i = 1; i <= k; i++) les(o, pm, pm + '-' + String(i + 1).padStart(2, '0'), st || 'completed'); };
  const I = id => ({ memberIds: [id] });
  mem('a', 'AYLA TEST', [PM, AY]); many(I('a'), PM, 6); les(I('a'), PM, EOM, 'planned'); les(I('a'), PM, EOM, 'planned');
  mem('b', 'BELMA TEST', [PM, AY]); many(I('b'), PM, 6);                                                       // kalan 2 takvimde yok
  mem('c', 'CANAN TEST', [PM, AY]); many(I('c'), PM, 7); les(I('c'), PM, PM + '-27', 'planned');               // geçmiş tarihli, işaretlenmemiş
  mem('d', 'DILEK TEST', [PM, AY]); many(I('d'), PM, 6); les(I('d'), PM, AY + '-01', 'completed');             // sarkan ders yapıldı, 1 kaldı
  mem('e', 'ELIF TEST', [PM, AY]); many(I('e'), PM, 7); les(I('e'), AY, EOM, 'planned');                       // bu ayın paketi de başladı
  mem('f', 'FERAH TEST', [PM, AY]); many(I('f'), PM, 8);                                                       // bitti
  mem('g', 'GONCA TEST', [AY]);                                                                                // hiç paketi yok
  mem('h', 'HALE TEST', [PM, AY]); many(I('h'), PM, 5); S.L[S.L.length - 1].isLastOfPackage = true;            // ⭐ erken kapandı
  // 2. paket — önceki ayda açılmış klon, bu ay satırı yok
  mem('k', 'KADER TEST', [PM, AY]); many(I('k'), PM, 8); mem('k2', 'KADER TEST (2. Paket)', [PM], { secondOfMember: 'k' }); many(I('k2'), PM, 3);
  // 2. paket — aynı ay: 1. paket sürerken 2. açılmış
  mem('m', 'MELDA TEST', [AY]); many(I('m'), AY, 5); mem('m2', 'MELDA TEST (2. Paket)', [AY], { secondOfMember: 'm' });
  // 2. paket kaydı pasife alınmış → yazmaz
  mem('p', 'PERI TEST', [PM, AY]); many(I('p'), PM, 8); mem('p2', 'PERI TEST (2. Paket)', [PM], { secondOfMember: 'p', archived: true, archivedAt: AY + '-01' }); many(I('p2'), PM, 3);
  // 2. paket bu ay da kayıtlı → kendi satırında yazar, kökte tekrar etmez
  mem('r', 'RANA TEST', [PM, AY]); many(I('r'), PM, 8); mem('r2', 'RANA TEST (2. Paket)', [PM, AY], { secondOfMember: 'r' }); many(I('r2'), PM, 3);
  // GRUP: kalan takvimde yok; ikiz (2. paket) grubu
  ['s1', 's2', 'u1', 'u2'].forEach(x => mem(x, x.toUpperCase() + ' GRUP', [PM, AY]));
  S.G.push({ id: 'G1', name: 'S1 - S2', size: 2, memberIds: ['s1', 's2'], defaultInstructorId: 'h1', defaultPackageId: 'p8', packages: [], monthlyMembers: { [PM]: ['s1', 's2'], [AY]: ['s1', 's2'] }, monthlyNotes: {} });
  many({ groupId: 'G1', memberIds: ['s1', 's2'] }, PM, 6);
  S.G.push({ id: 'G2', name: 'U1 - U2', size: 2, memberIds: ['u1', 'u2'], defaultInstructorId: 'h1', defaultPackageId: 'p8', packages: [], monthlyMembers: { [PM]: ['u1', 'u2'], [AY]: ['u1', 'u2'] }, monthlyNotes: {} });
  many({ groupId: 'G2', memberIds: ['u1', 'u2'] }, PM, 8);
  mem('u1k', 'U1 GRUP (2. Paket)', [PM], { secondOfMember: 'u1' }); mem('u2k', 'U2 GRUP (2. Paket)', [PM], { secondOfMember: 'u2' });
  S.G.push({ id: 'G2K', name: 'U1 - U2', secondOfGroup: 'G2', pkgNo: 2, size: 2, memberIds: ['u1k', 'u2k'], defaultInstructorId: 'h1', defaultPackageId: 'p8', packages: [], monthlyMembers: { [PM]: ['u1k', 'u2k'] }, monthlyNotes: {} });
  many({ groupId: 'G2K', memberIds: ['u1k', 'u2k'] }, PM, 4);
  w.__S = S;
  w.eval(`state.settings.groupPackageDays = 30; state.packageTypes = [{ id: 'p8', name: '8 Ders', sessions: 8, price: 4500 }]; state.instructors = [{ id: 'h1', name: 'HOCA BIR', shareRate: 30 }];
    state.members = JSON.parse(JSON.stringify(window.__S.M)); state.groups = JSON.parse(JSON.stringify(window.__S.G)); state.lessons = JSON.parse(JSON.stringify(window.__S.L)); state.payments = [];`);
  const show = ay => w.eval(`(function(){ const mm = document.getElementById('member-month'); mm.innerHTML = '<option value="${ay}">x</option>'; mm.value = '${ay}'; const a = JSON.stringify([state.members, state.groups, state.lessons, state.payments]); renderMembers(); return a === JSON.stringify([state.members, state.groups, state.lessons, state.payments]); })()`);
  const same = show(AY);
  const tr = name => [...d.querySelectorAll('#page-members tbody tr, #members-table tbody tr, tbody tr')].find(x => [...x.querySelectorAll('td b')].some(b => b.textContent.trim() === name));
  const run = name => { const r = tr(name); return r ? [...r.querySelectorAll('.pkg-prevrun')].map(x => x.textContent.trim()).join(' | ') : 'SATIR YOK'; };
  const red = name => { const r = tr(name); return !!r && !!r.querySelector('.pkg-nolesson'); };
  const eq = (name, exp, why) => t(why + ': ' + name + ' → ' + (exp || '(yok)'), run(name) === exp, run(name));

  console.log('[1] ÖNCEKİ AYIN PAKETİ — kalan hakka göre');
  eq('AYLA TEST', `⏳ ${P} paketi sürüyor · 2 ders kaldı`, 'planlı 2 ders bu ayda');
  eq('BELMA TEST', `⏳ ${P} paketi sürüyor · 2 ders kaldı, takvimde yok`, 'kalan dersler takvime yazılmamış');
  eq('CANAN TEST', `⏳ ${P} paketi sürüyor · 1 ders kaldı, işaretlenmemiş`, 'geçmiş tarihli planlı');
  eq('DILEK TEST', `⏳ ${P} paketi sürüyor · 1 ders kaldı, takvimde yok`, 'sarkan ders yapıldı, 1 hak kaldı');
  eq('ELIF TEST', `⏳ ${P} paketi sürüyor · 1 ders kaldı, takvimde yok`, 'bu ayın paketi başlamış olsa da not');
  t('ELIF: başlangıç tarihi de görünüyor', !!tr('ELIF TEST') && tr('ELIF TEST').textContent.includes(w.eval(`fmtDate('${EOM}')`)));
  eq('FERAH TEST', '', 'biten paket'); t('FERAH kırmızı "—"', red('FERAH TEST'));
  eq('GONCA TEST', '', 'önceki paketi yok'); t('GONCA kırmızı "—"', red('GONCA TEST'));
  eq('HALE TEST', '', '⭐ erken kapanan paket sürmez');
  console.log('[2] AYNI AYDA 2. PAKET');
  eq('KADER TEST', `⏳ ${P} 2. paketi sürüyor · 5 ders kaldı, takvimde yok`, '2. paketin bu ay satırı yok → kişinin satırında');
  eq('MELDA TEST (2. Paket)', `⏳ ${A} 1. paketi sürüyor · 3 ders kaldı, takvimde yok`, 'aynı ay 1. paket sürüyor');
  eq('MELDA TEST', '', '1. paketin kendi satırı (tarih yazıyor)');
  eq('PERI TEST', '', 'pasife alınmış 2. paket kaydı');
  eq('RANA TEST', '', '2. paketin kendi satırı var → kökte tekrar yok');
  eq('RANA TEST (2. Paket)', `⏳ ${P} 2. paketi sürüyor · 5 ders kaldı, takvimde yok`, '2. paketin kendi satırı');
  console.log('[3] GRUPLAR');
  eq('S1 GRUP', `⏳ ${P} paketi sürüyor · 2 ders kaldı, takvimde yok`, 'grup');
  eq('S2 GRUP', `⏳ ${P} paketi sürüyor · 2 ders kaldı, takvimde yok`, 'grubun her üyesi aynı');
  eq('U1 GRUP', `⏳ ${P} 2. paketi sürüyor · 4 ders kaldı, takvimde yok`, 'ikiz (2. paket) grubu');
  const cards = d.getElementById('members-cards').innerHTML;
  t('telefon: grup başlığında 2. paket', new RegExp('mc-gwin mc-prevrun">⏳ ' + P + ' 2\\. paketi sürüyor · 4 ders kaldı').test(cards));
  t('telefon: bireysel kart (son ders + kalan)', cards.includes(`⏳ ${P} paketi sürüyor (son ders ${w.eval(`fmtDate('${EOM}')`)}) · 2 ders kaldı`));
  t('telefon: 2. paket üyesi', cards.includes(`⏳ ${A} 1. paketi sürüyor · 3 ders kaldı`));
  console.log('[4] İLERİ AY + VERİ');
  t('liste çizimi hiçbir kaydı değiştirmiyor', same === true);
  t('önbellek çizimden sonra boş', w.eval('typeof __memo219 !== "undefined" && __memo219 === null'));
  // Bu ay içinde tamamlanacak planlı dersler gelecek aya "sürüyor" diye taşınmaz
  w.eval(`state.members.push({ id: 'z', name: 'ZEYNO TEST', joinDate: '2026-01-01', defaultPackageId: 'p8', packages: [], monthly: { '${AY}': { enrolled: true }, '${NX}': { enrolled: true } } });
    const son = addDaysISO('${NX}-01', -1); for (let i = 0; i < 7; i++) state.lessons.push({ id: 'Z' + i, date: '${AY}-01', time: '10:00', status: 'completed', memberIds: ['z'], packageMonth: '${AY}' });
    state.lessons.push({ id: 'Z8', date: son, time: '10:00', status: 'planned', memberIds: ['z'], packageMonth: '${AY}' });`);
  show(NX);
  eq('ZEYNO TEST', '', 'gelecek ay sayfası: ay bitmeden yapılacak ders sarkmaz');
} catch (e) { fail++; console.log('TEST COKTU', e.stack); }
console.log(`\nSONUC: ${pass} gecti, ${fail} kaldi`); process.exit(fail ? 1 : 0); }, 400);
