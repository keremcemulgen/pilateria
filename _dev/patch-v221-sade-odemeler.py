# -*- coding: utf-8 -*-
# v221 — Kerem 24.12: "Uygulamanın finans kısmında sadece eskisi gibi ödemeler gözüksün, bu detaylı gösterim ve alt sayfaları kaldır. Ödemeler nakit
# IBAN ve üyelerin ödeme listesi tarihleri vb." + kararlar: "Gider vb gerek yok, sadece üye ödemeleri: tarihleri, hangi ay ödemesi olduğu, miktarları,
# IBAN nakit mi" · otomatik düzenli kayıt ve Panel "Net Kâr" → "İkisi de dursun".
# Kayıt SİLİNMEZ: gider / hesap / düzenli kalem verisi ve kodu duruyor; ekran gizli kapsayıcıda, yalnız window.__FIN_DETAIL_221 === true iken çizilir (testler).
import io, re
P = 'pilateria.html'
s = io.open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, 'ANCHOR %dx (beklenen %d): %r' % (c, cnt, old[:160])
    s = s.replace(old, new)
def cut(a, b):  # a..b (ikisi dahil) parçasını çıkar, döndür
    global s
    assert s.count(a) == 1, (s.count(a), a); i = s.index(a); j = (s.index(b, i) + len(b)) if b else i + len(a)
    t = s[i:j]; s = s[:i] + s[j:]; return t

rep('<meta name="app-version" content="2026.12.24.143">', '<meta name="app-version" content="2026.12.24.144">')
rep("const APP_VERSION = '2026.12.24.143';", "const APP_VERSION = '2026.12.24.144';")

# --- sayfa: yalnız üye ödemeleri; eski finans gizli kapsayıcıda
cut('      <button class="btn" onclick="openPaymentModal()">+ Üye ödemesi</button>\n', '')
cut('      <input type="month" id="pay-month" onchange="renderPayments()">\n', '')
cut('      <select id="pay-member-filter" onchange="renderPayments()">', '</select>\n')
cut('    <div id="pay-summary" class="grid-stats"></div>\n', '')
i = s.index('<tbody id="payments-tbody"></tbody>'); a = s.rindex('    <div class="table-wrap">', 0, i); b = s.index('</table>\n    </div>\n', i) + len('</table>\n    </div>\n')
s = s[:a] + s[b:]
rep('<section class="page" id="page-payments">\n', '''<section class="page" id="page-payments">
  <!-- v221: yalnız üye ödemeleri (Kerem 24.12) -->
  <div class="card">
    <h2>💰 Üye Ödemeleri</h2>
    <div class="toolbar">
      <button class="btn" onclick="openPaymentModal()">+ Ödeme Kaydet</button>
      <input type="month" id="pay-month" onchange="renderPayments()" title="Hangi ayın ödemeleri">
      <button class="btn small secondary" onclick="document.getElementById('pay-month').value='';renderPayments()">Tüm aylar</button>
      <select id="pay-member-filter" onchange="renderPayments()">
        <option value="">Tüm üyeler</option>
      </select>
      <select id="pay-method-filter" onchange="renderPayments()">
        <option value="">Nakit + IBAN</option><option value="Nakit">Yalnız Nakit</option><option value="IBAN">Yalnız IBAN</option>
      </select>
    </div>
    <div id="pay-summary" class="grid-stats"></div>
    <div class="table-wrap">
      <table class="resp-cards">
        <thead><tr>
          <th>Ödeme Tarihi</th><th>Üye</th><th>Hangi Ay</th><th>Tutar</th><th>Yöntem</th><th>Not</th><th>İşlem</th>
        </tr></thead>
        <tbody id="payments-tbody"></tbody>
      </table>
    </div>
  </div>
  <div id="fin-legacy221" hidden style="display:none;"><!-- v221: ayrıntılı finans ekranı kaldırıldı; kayıtlar silinmedi -->
''')
i = s.index('id="fin-legacy221"'); j = s.index('\n</section>', i); s = s[:j] + '\n  </div>' + s[j:]

rep("    .mc-dates.mc-nolesson, .mc-gwin.mc-nolesson {", "    #payments-tbody td.pay-nonote221 { display:none !important; } #payments-tbody td.card-actions { display:flex !important; gap:8px; } #payments-tbody td.card-actions .btn { flex:1; margin:0; } /* v221 telefon */\n    .mc-dates.mc-nolesson, .mc-gwin.mc-nolesson {")
# --- çizim
rep('function renderFinance196() {\n', '''function finSimple221() { return window.__FIN_DETAIL_221 !== true; } // v221: ayrıntılı finans kapalı (true yalnız testlerde)
function renderFinance196() {
  if (finSimple221()) return; // v221
''')
rep("function finAutoPayDues209() {\n", "function finAutoPayDues209() {\n  if (finSimple221()) return 0; // v221 (Kerem \"İkisi de dursun\"): düzenli kalemler kendiliğinden ödendi yazılmaz\n")
rep("function finEnsureTemplateDues196() {\n", "function finEnsureTemplateDues196() {\n  if (finSimple221()) return 0; // v221: yeni düzenli kalem üretilmez\n")
rep("  try { renderExpenses(mm || currentMonth()); } catch(e) {} // v127\n  try { renderTaxLedger(mm || currentMonth()); } catch(e) {} // v137\n",
    "  if (!finSimple221()) { try { renderExpenses(mm || currentMonth()); } catch(e) {} try { renderTaxLedger(mm || currentMonth()); } catch(e) {} } // v127 · v137 · v221\n")
a = s.index("  const total = list.reduce((a,b)=>a+(+b.amount||0),0);\n  const totalSess"); b = s.index("// ========== REPORTS ==========", a)
s = s[:a] + '''  const __ym = (document.getElementById('pay-method-filter') || {}).value || '';
  const __sum = l => l.reduce((a,b)=>a+(+b.amount||0),0);
  const __cash = list.filter(p=>p.method==='Nakit'), __iban = list.filter(p=>p.method==='IBAN'), __oth = list.filter(p=>p.method!=='Nakit' && p.method!=='IBAN'); // eski kayıtlar: kredi kartı / yöntemsiz
  const __box = (cls, lbl, l) => `<div class="stat ${cls}"><div class="label">${lbl}</div><div class="value">${money(__sum(l))} ₺</div><div style="font-size:11px;color:var(--muted);">${l.length} ödeme</div></div>`;
  document.getElementById('pay-summary').innerHTML = __box('ok', 'Toplam', list) + __box('warn', '💵 Nakit', __cash) + __box('blue', '🏦 IBAN', __iban) + (__oth.length ? __box('', 'Diğer', __oth) : '');
  if (__ym) list = list.filter(p=>p.method===__ym);
  const tb = document.getElementById('payments-tbody');
  if (!list.length) { tb.innerHTML = `<tr><td colspan="7"><div class="empty">Kayıt yok.</div></td></tr>`; return; }
  tb.innerHTML = list.map(p=>{
    const pm = paymentMonthOf(p), refund = p.refund || (+p.amount || 0) < 0;
    const groupCell = p.groupId ? `<br><small style="color:var(--p2)">👯 ${groupNameForMonth(p.groupId, p.packageMonth || String(p.date||'').slice(0,7))}</small>${__poolBadge177(p)}` : ''; // v177 (P1): askida/fazla odeme rozeti
    const methodBadge = p.method==='IBAN' ? '<span class="badge blue">IBAN</span>' : (p.method==='Nakit' ? '<span class="badge">Nakit</span>' : (p.method||'—'));
    return `<tr>
      <td data-label="Ödeme Tarihi">${fmtDate(p.date)}</td>
      <td data-label="Üye" class="card-title">${memberName(p.memberId)}${groupCell}</td>
      <td data-label="Hangi Ay">${pm ? escapeHtml(pkgMonthLabel(pm) || pm) : '—'}</td>
      <td data-label="Tutar"><b>${money(p.amount)} ₺</b>${refund ? ' <span class="badge" style="background:#fdecea;color:#b3261e;">↩️ İade</span>' : ''}</td>
      <td data-label="Yöntem">${methodBadge}</td>
      <td data-label="Not"${(p.note || p.campaignName) ? '' : ' class="pay-nonote221"'}>${p.campaignName ? `<small style="color:var(--muted)">🎉 ${p.campaignName}</small> ` : ''}${p.note||''}</td>
      <td class="card-actions"><button class="btn small secondary no-print" onclick="printReceipt('${p.id}')" title="Yazdırılabilir makbuz">🧾</button> <button class="btn small secondary" onclick="openPaymentModal('${p.memberId}','${p.id}')">Düzenle</button></td>
    </tr>`;
  }).join('');
}

''' + s[b:]
rep("  try { if (typeof renderReports === 'function') renderReports(); } catch(e) { console.error('renderReports', e); }", "  try { if (typeof renderReports === 'function' && !finSimple221()) renderReports(); } catch(e) { console.error('renderReports', e); }")

# --- Panel: Net Kâr kutusu kalktı
rep('<div class="stat blue"><div class="label" id="s-netprofit-label"', '<div class="stat blue" id="s-netprofit-card221" hidden style="display:none;"><div class="label" id="s-netprofit-label"')
rep("(tahsilat = bu ayın paketleri, Üyeler › Ödenmiş ile aynı · net kâr = para esası, Finans › Özet ile aynı)", "(tahsilat = bu ayın paketleri için alınan ödemeler)")
rep(" — Üyeler › Ödenmiş ile aynı. O ay kasaya giren para: Finans › Özet\"", " — Finans sayfasındaki toplamla aynı\"")

rep(" ve sonrası hesaba girer (Finans › 🏦 Hesaplar › Finans başlangıç ayı)</div>'", " ve sonrası listelenir</div>'")
# --- personel izinleri: Raporlar bölümü yok
rep("  box.innerHTML = STAFF_SECTIONS.map(s => {", "  box.innerHTML = STAFF_SECTIONS.filter(s => !(s.key === 'reports' && finSimple221())).map(s => { // v221")
rep("  if (perms.reports && !perms.payments) document", "  if (!finSimple221() && perms.reports && !perms.payments) document")
rep("label:'💰 Finans (Ödemeler)'", "label:'💰 Finans (Üye ödemeleri)'")
io.open(P, 'w', encoding='utf-8').write(s)
W = 'sw.js'
w = io.open(W, encoding='utf-8').read()
assert w.count("const CACHE_NAME = 'pilateria-v220-2026-12-24-143';") == 1
w = w.replace("const CACHE_NAME = 'pilateria-v220-2026-12-24-143';", "const CACHE_NAME = 'pilateria-v221-2026-12-24-144';")
io.open(W, 'w', encoding='utf-8').write(w)
print('v221 OK')
