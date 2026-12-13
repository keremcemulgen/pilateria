// v218 (Kerem 13.12): "Hocalara hazırlanan ders rapor mesajında üye isimleri kaldırılsın sadece saat yazsin"
// Takvim › 📋 Hoca Ders Raporu (openDayReport): hocaya giden mesajda HER ders satırı yalnız saat ("• 10:00"); üye adı, grup adı,
// kişi sayısı YOK. Selamlama/tarih/kapanış aynen; yanan/iptal ders yine yok; saat sırası korunur. Ekrandaki "hoca atanmamış" uyarısı
// (yalnız Kerem görür, mesaja girmez) değişmez. Yamasız v217'de FAIL etmeli.
const fs = require('fs'); const { JSDOM } = require('jsdom');
const html = fs.readFileSync(process.argv[2], 'utf-8');
let pass = 0, fail = 0;
function t(n, c, x) { if (c) { pass++; console.log('  OK ', n); } else { fail++; console.log('  FAIL', n, x !== undefined ? '-> ' + x : ''); } }
const dom = new JSDOM(html, { runScripts: 'dangerously', url: 'https://localhost/p.html', pretendToBeVisual: true, beforeParse(w) {
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
  w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}) }); if (!w.structuredClone) w.structuredClone = o => JSON.parse(JSON.stringify(o));
  Object.defineProperty(w.navigator, 'serviceWorker', { value: { register: () => Promise.resolve({}), getRegistrations: () => Promise.resolve([]) }, configurable: true });
  w.__PL_DLG_AUTO__ = () => null; w.alert = () => {}; w.confirm = () => true; w.prompt = () => null; w.scrollTo = () => {};
} });
const w = dom.window;
setTimeout(() => { try {
  const D = w.eval('todayISO()'), AY = D.slice(0, 7);
  w.eval(`['renderCalendar','renderArchive'].forEach(f=>window[f]=function(){}); window.plToast=function(){};
    state.settings.reformers=10; state.packageTypes=[{id:'p8',name:'8 Ders',sessions:8,price:6500}];
    state.instructors=[{id:'h1',name:'AYŞE HOCA',shareRate:30},{id:'h2',name:'BURCU HOCA',shareRate:30}];
    const mk=(id,n)=>({id,name:n,joinDate:'2026-01-01',packages:[],monthly:{'${AY}':{enrolled:true}},totalPrice:6500});
    state.members=[mk('a','ZEYNEP DENEME'),mk('b','SELIN DENEME'),mk('c','MERVE DENEME'),mk('d','DERYA DENEME')];
    state.groups=[{id:'g1',name:'ZEYNEP DENEME - SELIN DENEME',size:2,memberIds:['a','b'],packages:[],monthlyMembers:{'${AY}':['a','b']},monthlyNotes:{}}];
    state.lessons=[
      {id:'l3',groupId:'',memberIds:['c'],date:'${D}',time:'18:30',status:'planned',packageMonth:'${AY}',instructorId:'h1',size:1},
      {id:'l1',groupId:'g1',memberIds:['a','b'],date:'${D}',time:'10:00',status:'planned',packageMonth:'${AY}',instructorId:'h1',size:2},
      {id:'l2',groupId:'',memberIds:['d'],date:'${D}',time:'12:15',status:'completed',packageMonth:'${AY}',instructorId:'h1',size:1},
      {id:'lx',groupId:'',memberIds:['d'],date:'${D}',time:'14:00',status:'cancelled',packageMonth:'${AY}',instructorId:'h1',size:1},
      {id:'ly',groupId:'',memberIds:['c'],date:'${D}',time:'15:00',status:'missed',packageMonth:'${AY}',instructorId:'h1',size:1},
      {id:'l4',groupId:'',memberIds:['d'],date:'${D}',time:'09:00',status:'planned',packageMonth:'${AY}',instructorId:'h2',size:1},
      {id:'l5',groupId:'',memberIds:['c'],date:'${D}',time:'11:00',status:'planned',packageMonth:'${AY}',instructorId:'',size:1}];
    state.payments=[]; calAnchor=parseISO('${D}'); openDayReport();`);
  const m1 = w.eval("__dayReportTexts['h1']") || '', m2 = w.eval("__dayReportTexts['h2']") || '';
  console.log('[1] Hoca mesajında yalnız saatler');
  t('AYŞE HOCA mesajı: ders satırları yalnız saat (10:00, 12:15, 18:30 — sıralı)', /\n\n• 10:00\n• 12:15\n• 18:30\n\n/.test(m1), JSON.stringify(m1));
  t('üye adları YOK', !/ZEYNEP|SELIN|MERVE|DERYA/.test(m1) && !/DERYA/.test(m2), JSON.stringify(m1));
  t('grup adı ve kişi sayısı YOK', !/ - |kişi/.test(m1.split('\n\n')[1] || ''), JSON.stringify(m1));
  t('iptal (14:00) ve yanan (15:00) ders YOK', !/14:00|15:00/.test(m1));
  t('selamlama, tarih ve kapanış aynen', /^Merhaba AYŞE HOCA Hoca 🌸\n/.test(m1) && /günü dersleriniz:/.test(m1) && /İyi dersler! 🙏$/.test(m1), JSON.stringify(m1));
  t('BURCU HOCA mesajı: • 09:00', /\n\n• 09:00\n\n/.test(m2), JSON.stringify(m2));
  console.log('[2] Ekranda Kerem için');
  const body = w.document.getElementById('dr-body').textContent;
  t('ekrandaki mesaj kutusu da yalnız saat (ad yok)', !/ZEYNEP|SELIN/.test([...w.document.querySelectorAll('#dr-body pre')].map(p => p.textContent).join('')));
  t('hoca atanmamış ders uyarısı ekranda kalır (11:00)', /Hoca atanmamış 1 ders/.test(body) && /11:00/.test(body), body.slice(0, 200));
  console.log('\nSONUC: ' + pass + ' gecti, ' + fail + ' kaldi');
  process.exit(fail ? 1 : 0);
} catch (e) { console.log('TEST COKTU', e && e.stack || e); process.exit(2); } }, 1200);
