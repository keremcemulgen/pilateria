// v220 (Kerem 24.12): "mevcut ders kayıtları, veriler herhangi bir kotaya takılmadığından emin ol". iPhone deposu ~2,5M karakter; ana kayıt ayda
// ~180K büyüyor → bütçenin %60'ı aşılınca ana kayıt sıkıştırılır, açılışta/yedeklerde birebir çözülür. + v212 else hatası: başarılı gönderimden
// sonra 15 sn'de bir boş gönderim. + silme/yazma istekleri parçalı. Yamasız v219'da FAIL etmeli.
const fs = require('fs'); const { JSDOM } = require('jsdom');
const html = fs.readFileSync(process.argv[2], 'utf-8');
let pass = 0, fail = 0;
function t(n, c, x) { if (c) { pass++; console.log('  OK ', n); } else { fail++; console.log('  FAIL', n, x !== undefined ? '-> ' + String(x).slice(0, 300) : ''); } }
const msgs = [];
function boot(seed, budget) { return new JSDOM(html, { runScripts: 'dangerously', url: 'https://localhost/p.html', pretendToBeVisual: true, storageQuota: 20000000, beforeParse(w) {
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
  w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}) }); if (!w.structuredClone) w.structuredClone = o => JSON.parse(JSON.stringify(o));
  Object.defineProperty(w.navigator, 'serviceWorker', { value: { register: () => Promise.resolve({}), getRegistrations: () => Promise.resolve([]) }, configurable: true });
  w.__PL_DLG_AUTO__ = (o) => (o && o.input ? null : true); w.alert = (m) => { msgs.push(String(m)); }; w.confirm = () => true; w.prompt = () => null; w.scrollTo = () => {};
  if (budget) w.__PIL_LS_BUDGET = budget; if (seed) for (const k in seed) w.localStorage.setItem(k, seed[k]);
} }).window; }
const tick = ms => new Promise(r => setTimeout(r, ms || 0));
const dump = w => { const o = {}; for (let i = 0; i < w.localStorage.length; i++) { const k = w.localStorage.key(i); o[k] = w.localStorage.getItem(k); } return o; };
const core = w => w.eval('JSON.stringify([state.members, state.groups, state.lessons, state.payments])');
const fill = (w, k) => w.eval(`(function(){ state.instructors = [{ id: 'h1', name: 'HOCA ÇĞİÖŞÜ', shareRate: 30 }]; state.packageTypes = [{ id: 'p8', name: '8 Ders', sessions: 8, price: 4500 }];
  state.members = Array.from({ length: 60 }, function(_, i){ return { id: 'm' + i, name: 'ÜYE ŞĞ ' + i, joinDate: '2026-01-01', monthly: { '2026-10': { enrolled: true } }, packages: [], archived: false, note: '' }; });
  state.lessons = Array.from({ length: ${k} }, function(_, i){ return { status: i % 3 ? 'completed' : 'planned', id: uid(), date: '2026-10-' + String(1 + i % 28).padStart(2, '0'), time: '10:00', durationMin: 60, instructorId: 'h1', size: 1, memberIds: ['m' + (i % 60)], excludedMemberIds: [], groupId: '', packageMonth: '2026-10', packageOwnerType: 'member', packageOwnerId: 'm' + (i % 60), note: 'ıİ€ ' + i, isLastOfPackage: false, instructorRateOverride: null }; }); state.payments = []; })()`);
const raw = (w) => w.localStorage.getItem('pilateria') || '';

setTimeout(async () => { try {
  console.log('[1] KOTA — ana kayıt büyüyünce sıkışır, açılışta birebir geri gelir');
  { const w = boot(null, 2300000); await tick(900); fill(w, 200); t('küçük kayıt: save() başarılı ve düz JSON (biçim değişmedi)', w.eval('save()') === true && raw(w)[0] === '{', raw(w).slice(0, 20));
    fill(w, 9000); const json = w.eval('JSON.stringify(state).length'); const ok = w.eval('save()');
    t('9.000 ders (' + json + ' karakter, iPhone sınırının üstünde): kayıt başarılı', json > 2500000 && ok === true, json + ' ' + ok);
    t('depoda ana kayıt bütçenin çok altında', raw(w).length < 800000 && raw(w).length > 1000, raw(w).length);
    t('toplam yerel depo ≤ iPhone bütçesi', w.eval('__pilLsUsed203()') <= 2300000, w.eval('__pilLsUsed203()'));
    const c = core(w), seed = dump(w); w.close();
    const w2 = boot(seed, 2300000); await tick(1200);
    t('yeniden açılış: 9.000 ders ve tüm kayıtlar BİREBİR', w2.eval('state.lessons.length') === 9000 && core(w2) === c, w2.eval('state.lessons.length'));
    t('açılışta "bozulma / depo dolu" uyarısı yok', !msgs.some(m => /BOZULMA|DEPO DOLU/.test(m)), msgs.join('|'));
    w2.eval("try { localStorage.removeItem('pilateria_daily_' + new Date().toISOString().slice(0, 10)); __pilDailySnapshot(); } catch(e) {}");
    const dk = Object.keys(dump(w2)).find(k => /^pilateria_daily_/.test(k));
    t('günlük yedek sıkıştırılmış ana kayıttan da doğru alınıyor', !!dk && (() => { try { return JSON.parse(w2.eval(`__pilBackupGet('${dk}')`)).lessons.length === 9000; } catch (e) { return false; } })(), dk);
    w2.eval("state.lessons = state.lessons.slice(0, 100); save();"); t('kayıt küçülünce yeniden düz JSON', raw(w2)[0] === '{'); w2.close(); }
  { const w = boot(null, 4600000); await tick(900); fill(w, 9000); w.eval('save()'); t('bilgisayar/Android bütçesinde de (4,6M) kayıt sığıyor', w.eval('__pilLsUsed203()') <= 4600000 && raw(w).length > 1000, w.eval('__pilLsUsed203()')); w.close(); }

  console.log('[2] SENKRON — başarılı gönderimden sonra boş gönderim döngüsü yok; başarısızda yeniden dener');
  { const w = boot(); await tick(900);
    w.eval(`['renderMembers','renderDashboard','renderGroups','renderCalendar','__refreshUIInPlace','__refreshUIWhenIdle'].forEach(function(f){ window[f] = function(){}; });
      window.__req = []; window.__failUp = false;
      sbClient = { from: function(tab){ return { upsert: function(u){ __req.push(['up', tab, u.length]); return Promise.resolve({ error: __failUp ? { message: 'x' } : null }); }, delete: function(){ return { in: function(c, ids){ __req.push(['del', tab, ids.length]); return Promise.resolve({ error: null }); } }; },
        select: function(){ const q = { order: () => q, range: () => q, then: (a, b) => Promise.resolve({ data: [], count: 0, error: null }).then(a, b) }; return q; } }; }, channel: function(){ const c = { state: 'joined', on: () => c, subscribe: () => c }; return c; }, removeChannel: function(){} };
      __sbBaseReady = true; __sbShadow = {}; __sbVer = {}; window.__t15 = 0; const __st = window.setTimeout; window.setTimeout = function(f, ms){ if (ms === 15000) window.__t15++; return __st.apply(window, arguments); };`);
    fill(w, 1200); await w.eval('sbDiffPush()'); w.eval('__req.length = 0; __t15 = 0;');
    w.eval("state.payments.push({ id: 'py1', memberId: 'm1', amount: 100, date: '2026-10-05', packageMonth: '2026-10' });");
    await w.eval('sbDiffPush()');
    t('ödeme gönderildi (yalnız değişen 1 kayıt)', w.eval("JSON.stringify(__req)") === '[["up","payments",1]]', w.eval('JSON.stringify(__req)'));
    t('başarılı gönderimden sonra 15 sn tekrar KURULMUYOR', w.eval('__t15') === 0, w.eval('__t15'));
    w.eval("__failUp = true; state.payments[0].amount = 200;"); await w.eval('sbDiffPush()'); t('başarısız gönderimde 15 sn tekrar kuruluyor (veri kaybolmaz)', w.eval('__t15') === 1, w.eval('__t15'));
    console.log('[3] İSTEKLER PARÇALI');
    w.eval("__failUp = false; __req.length = 0; __sbShadow.lessons = {};"); await w.eval('sbDiffPush()');
    t('1.200 ders 500 + 500 + 200 olarak yazılıyor', w.eval("JSON.stringify(__req.filter(r => r[0] === 'up' && r[1] === 'lessons').map(r => r[2]))") === '[500,500,200]', w.eval('JSON.stringify(__req)'));
    w.eval("__req.length = 0; window.__pilAllowMassDelete = Date.now(); const __gone = state.lessons.slice(0, 250); state.lessons = state.lessons.slice(250); const __h = __pilTombHas; __pilTombHas = function(tb, id){ return tb === 'lessons' ? __gone.some(function(g){ return g.id === id; }) : __h(tb, id); };");
    await w.eval('sbDiffPush()');
    t('250 silme 100 + 100 + 50 olarak gidiyor', w.eval("JSON.stringify(__req.filter(r => r[0] === 'del').map(r => r[2]))") === '[100,100,50]', w.eval('JSON.stringify(__req)')); w.close(); }
} catch (e) { fail++; console.log('TEST COKTU', e.stack); }
console.log(`\nSONUC: ${pass} gecti, ${fail} kaldi`); process.exit(fail ? 1 : 0); }, 100);
