// v221 (Kerem 24.12): "Finans kısmında sadece eskisi gibi ödemeler gözüksün, detaylı gösterim ve alt sayfaları kaldır" — tarih, hangi ay, tutar,
// Nakit/IBAN. Kararlar: gider yok; otomatik düzenli kayıt ve Panel Net Kâr durur. Veri SİLİNMEZ. Yamasız v220'de FAIL etmeli.
const fs = require('fs'); const { JSDOM } = require('jsdom');
const html = fs.readFileSync(process.argv[2], 'utf-8');
const dom = new JSDOM(html, { runScripts: 'dangerously', url: 'https://localhost/p.html', pretendToBeVisual: true, beforeParse(w) {
  w.matchMedia = w.matchMedia || (q => ({ matches: false, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
  w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}) }); if (!w.structuredClone) w.structuredClone = o => JSON.parse(JSON.stringify(o));
  Object.defineProperty(w.navigator, 'serviceWorker', { value: { register: () => Promise.resolve({}), getRegistrations: () => Promise.resolve([]) }, configurable: true });
  w.__PL_DLG_AUTO__ = (o) => (o && o.input ? null : true); w.alert = () => {}; w.confirm = () => true; w.prompt = () => null; w.scrollTo = () => {};
} });
const w = dom.window, d = w.document; let pass = 0, fail = 0;
function t(n, c, x) { if (c) { pass++; console.log('  OK ', n); } else { fail++; console.log('  FAIL', n, x !== undefined ? '-> ' + String(x).slice(0, 300) : ''); } }
const vis = el => { for (let e = el; e && e !== d.body; e = e.parentElement) { if (e.hidden || /display:\s*none/.test(e.getAttribute('style') || '')) return false; } return !!el; };
setTimeout(() => { try {
  w.eval(`state.members = [{ id: 'a', name: 'AYSE DENEME', joinDate: '2026-01-01', monthly: {}, packages: [] }, { id: 'b', name: 'BURCU DENEME', joinDate: '2026-01-01', monthly: {}, packages: [] }];
    state.payments = [
      { id: 'p1', memberId: 'a', amount: 4500, date: '2026-12-03', packageMonth: '2026-11', method: 'Nakit', sessions: 8 },
      { id: 'p2', memberId: 'b', amount: 6500, date: '2026-11-05', packageMonth: '2026-11', method: 'IBAN', sessions: 8, note: 'dekont geldi' },
      { id: 'p3', memberId: 'b', amount: -500, date: '2026-11-09', packageMonth: '2026-11', method: 'IBAN', refund: true },
      { id: 'p4', memberId: 'a', amount: 1000, date: '2026-10-02', packageMonth: '2026-10', method: 'Kredi Kartı' }];
    state.expenses = [{ id: 'e1', date: '2026-11-01', amount: 33000, category: 'Kira', status: 'paid' }];
    state.finAccounts.forEach(function(a){ a.openingDate = '2026-10-01'; a.openingBalance = 1000; });
    state.finTemplates = [{ id: 't1', kind: 'template', title: 'Kira', amount: 33000, day: 1, dtype: 'expense', accountId: FIN_ACC_BANK, active: true, startMonth: '2026-10' }];
    state.finDues = [{ id: 'due1', kind: 'due', status: 'open', templateId: 't1', dtype: 'expense', title: 'Kira', amount: 33000, dueDate: '2026-11-01' }]; window.__sbPulledOk209 = true;`);
  const snap = () => w.eval('JSON.stringify([state.payments, state.expenses, state.finAccounts, state.finTemplates, state.finDues, state.finMoves])'); const s0 = snap();
  const go = (ay, mt) => { d.getElementById('pay-month').value = ay; const m = d.getElementById('pay-method-filter'); if (m) m.value = mt || ''; w.eval('__finTab196 = ""; renderPayments();'); };
  w.eval("switchPage('payments')"); go('2026-11');
  const pg = d.getElementById('page-payments'); const rows = () => [...d.querySelectorAll('#payments-tbody tr')].map(r => [...r.querySelectorAll('td')].map(c => c.textContent.replace(/\s+/g, ' ').trim()));
  console.log('[1] SAYFA SADE');
  t('alt sekmeler görünmüyor', !vis(d.getElementById('fin-tabs')));
  ['fin-panel-ozet', 'fin-panel-rapor', 'fin-panel-accounts', 'expenses-card', 'fin-moves-card', 'fin-balance-line'].forEach(i => t(i + ' görünmüyor', !vis(d.getElementById(i))));
  t('ödeme listesi, ay ve üye seçimi görünür', ['payments-tbody', 'pay-month', 'pay-member-filter', 'pay-summary'].every(i => vis(d.getElementById(i))));
  t('sayfada gider / kart ekstresi / para aktar düğmesi yok', ![...pg.querySelectorAll('button')].some(b => vis(b) && /Gider|ekstre|aktar|Rapor|Hesap/i.test(b.textContent)));
  t('sütunlar: tarih, üye, hangi ay, tutar, yöntem', /Tarih.*Üye.*Hangi Ay.*Tutar.*Yöntem/.test([...pg.querySelectorAll('th')].filter(vis).map(x => x.textContent).join(' ')));
  console.log('[2] LİSTE VE TOPLAMLAR');
  const box = () => d.getElementById('pay-summary').textContent.replace(/\s+/g, ' ');
  t('Kasım: Toplam 10.500 · Nakit 4.500 · IBAN 6.000 (iade düşülmüş)', /Toplam\s*10\.500[^₺]*₺\s*3 ödeme.*Nakit\s*4\.500[^₺]*₺\s*1 ödeme.*IBAN\s*6\.000[^₺]*₺\s*2 ödeme/.test(box()), box());
  const r = rows(); t('3 satır, en yeni üstte; Aralık’ta alınan Kasım ödemesi "Kasım" yazıyor', r.length === 3 && /03\.12\.2026/.test(r[0][0]) && /AYSE/.test(r[0][1]) && /Kasım/.test(r[0][2]) && /Nakit/.test(r[0][4]), JSON.stringify(r));
  t('iade işaretli, not görünüyor', r.some(x => /İade/.test(x[3])) && r.some(x => /dekont geldi/.test(x[5])), JSON.stringify(r));
  go('2026-11', 'IBAN'); t('Yalnız IBAN süzgeci 2 satır', rows().length === 2 && rows().every(x => /IBAN/.test(x[4])), JSON.stringify(rows()));
  go(''); t('Tüm aylar: 4 satır; eski kredi kartı kaydı "Diğer" kutusunda (kaybolmaz)', rows().length === 4 && /Diğer\s*1\.000/.test(box()), box());
  console.log('[3] OTOMATİK KAYIT VE PANEL');
  t('düzenli kalem kendiliğinden ödendi yazılmıyor', w.eval('finAutoPayDues209()') === 0 && w.eval('state.expenses.length') === 1);
  t('yeni düzenli kalem üretilmiyor', !w.eval('finEnsureTemplateDues196()') && w.eval('state.finDues.length') === 1);
  w.eval("switchPage('dashboard'); renderDashboard();"); t('Panelde Net Kâr kutusu yok, tahsilat kutusu var', !vis(d.getElementById('s-netprofit')) && vis(d.getElementById('s-revenue')));
  w.eval("switchPage('reports')"); t('eski Raporlar bağlantısı ödemelere gider', pg.classList.contains('active') && !vis(d.getElementById('fin-panel-rapor')));
  t('gider, hesap, düzenli kalem ve ödeme kayıtları AYNEN duruyor', snap() === s0);
} catch (e) { fail++; console.log('TEST COKTU', e.stack); }
console.log(`\nSONUC: ${pass} gecti, ${fail} kaldi`); process.exit(fail ? 1 : 0); }, 700);
