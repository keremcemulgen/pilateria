# -*- coding: utf-8 -*-
# v222 — Kerem 25.12 (sigorta puantaj defteri fotoğrafı): "Hocaların her ay günlük ders sayılarını buraya girebileceğim şekilde gün gün ve toplam
# olarak rapor şeklinde vermesini istiyorum; hocalar sayfasında her hoca için olan sayfaya koy".
# Defterin iki sayfasıyla aynı düzen: 1–19 | 20–31 + Toplam; ders yoksa X. Sayım = bordro saati (v135: yapıldı + yandı, her ders 1), TARİHE göre. Veri yazmaz.
import io
P = 'pilateria.html'
s = io.open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, 'ANCHOR %dx (beklenen %d): %r' % (c, cnt, old[:160])
    s = s.replace(old, new)
rep('<meta name="app-version" content="2026.12.24.144">', '<meta name="app-version" content="2026.12.25.145">')
rep("const APP_VERSION = '2026.12.24.144';", "const APP_VERSION = '2026.12.25.145';")
rep("  .inst-breakdown {", """  /* v222: sigorta puantajı — defterdeki gibi 1–19 | 20–31 + toplam */
  .pnt222 { display:flex; flex-wrap:wrap; gap:8px 14px; margin-top:8px; }
  .pnt222 .pnt-g { display:grid; flex:1 1 300px; border:1px solid var(--border,#ddd); border-radius:8px; overflow:hidden; text-align:center; }
  .pnt222 .pnt-g.a { grid-template-columns:repeat(19, minmax(0,1fr)); flex-grow:19; }
  .pnt222 .pnt-g.b { flex-grow:15; }
  .pnt222 .pnt-g > div { padding:5px 0; border-left:1px solid var(--border,#ddd); font-size:15px; font-weight:700; min-width:0; }
  .pnt222 .pnt-g > div.h { font-size:11px; font-weight:500; color:var(--muted); background:rgba(127,127,127,.08); border-bottom:1px solid var(--border,#ddd); }
  .pnt222 .pnt-g > div.x { color:var(--muted); font-weight:400; }
  .pnt222 .pnt-g > div.sun { background:rgba(127,127,127,.16); }
  .pnt222 .pnt-g > div.f { border-left:none; }
  .pnt222 .pnt-g > div.tot { background:rgba(19,147,106,.14); }
  .inst-breakdown {""")
rep("// ========== INSTRUCTOR SALARIES ==========\n", """// ===== v222: SİGORTA PUANTAJI — hoca × ay × gün ders sayısı. Kaynak instructorEarningsForMonth (bordro saatiyle AYNI dersler); yalnız okur. =====
function puantaj222(instructorId, ay) {
  const p = String(ay || '').split('-').map(Number), n = new Date(p[0], p[1], 0).getDate(), today = todayISO();
  const days = []; for (let d = 1; d <= n; d++) { const iso = ay + '-' + String(d).padStart(2, '0'); days.push({ d: d, iso: iso, n: 0, future: iso > today, sun: parseISO(iso).getDay() === 0 }); }
  const by = {}; days.forEach(function(x){ by[x.iso] = x; });
  const ls = instructorEarningsForMonth(instructorId, ay).lessons; ls.forEach(function(l){ const x = by[String(l.date).slice(0, 10)]; if (x) x.n++; });
  const seen = {}, same = []; ls.forEach(function(l){ const k = l.date + ' ' + (l.time || ''); if (seen[k] && same.indexOf(k) === -1) same.push(k); seen[k] = 1; });
  // işaretlenmemiş: günü geçmiş ama hâlâ "planlı" (boş kayıt hariç) → puantaja girmez, uyarılır
  const open = (state.lessons || []).filter(function(l){ return l && l.instructorId === instructorId && l.status === 'planned' && String(l.date || '').slice(0, 7) === ay && l.date < today && (l.memberIds || []).length; }).map(function(l){ return l.date; }).sort();
  return { days: days, total: days.reduce(function(a, x){ return a + x.n; }, 0), open: open, same: same };
}
function __puantajCell222(x) { return x.n ? String(x.n) : (x.future ? '' : 'X'); } // günü gelmemiş = boş
function __puantajHtml222(instructorId, ay, lbl) {
  if (!ay) return '';
  const P = puantaj222(instructorId, ay);
  const grid = function(list, cls, tot){
    const c = function(x, i, h){ return '<div class="' + (h ? 'h' : (x.n ? '' : 'x')) + (x.sun ? ' sun' : '') + (i ? '' : ' f') + '"' + (h ? '' : ' data-day="' + x.d + '"') + '>' + (h ? x.d : __puantajCell222(x)) + '</div>'; };
    return '<div class="pnt-g ' + cls + '"' + (tot ? ' style="grid-template-columns:repeat(' + list.length + ', minmax(0,1fr)) minmax(0,3fr);"' : '') + '>' + list.map(function(x, i){ return c(x, i, 1); }).join('') + (tot ? '<div class="h tot">Toplam</div>' : '')
      + list.map(function(x, i){ return c(x, i, 0); }).join('') + (tot ? '<div class="tot" data-day="toplam">' + P.total + '</div>' : '') + '</div>';
  };
  const uniq = P.open.filter(function(x, i, a){ return a.indexOf(x) === i; });
  return '<div class="puantaj222" data-inst="' + instructorId + '"><div class="row between" style="margin-top:14px;align-items:center;gap:8px;"><h3 style="margin:0;font-size:14px;">🗒️ ' + lbl + ' — Sigorta Puantajı</h3><button class="btn small secondary no-print" onclick="printPuantaj222(\\'' + ay + '\\')" title="Bütün hocaların puantajını tek sayfada yazdır ya da PDF kaydet">🖨️ Yazdır</button></div>'
    + '<div class="pnt222">' + grid(P.days.slice(0, 19), 'a', false) + grid(P.days.slice(19), 'b', true) + '</div>'
    + '<div style="font-size:11.5px;color:var(--muted);margin-top:5px;">Günlük ders sayısı (yapılan + yanan; her ders 1 saat). X = ders yok, boş = günü gelmedi, gri = pazar.</div>'
    + (P.open.length ? '<div class="pnt-open222" style="font-size:12.5px;color:var(--bad);margin-top:4px;">⚠️ ' + P.open.length + ' ders hâlâ "planlı", puantaja girmedi: ' + uniq.map(fmtShort).join(', ') + '. Takvimden yapıldı / yandı işaretle.</div>' : '')
    + (P.same.length ? '<div class="pnt-same222" style="font-size:12.5px;color:var(--warn);margin-top:4px;">ℹ️ Aynı saatte birden fazla ders var, ayrı ayrı sayıldı: ' + P.same.map(function(k){ return fmtShort(k.slice(0, 10)) + k.slice(10); }).join(', ') + '</div>' : '')
    + '</div>';
}
function printPuantaj222(ay) {
  const list = (state.instructors || []).map(function(i){ return { i: i, P: puantaj222(i.id, ay) }; }).filter(function(x){ return x.P.total > 0; });
  if (!list.length) { alert('Bu ay puantaja girecek ders yok.'); return; }
  const lbl = parseISO(ay + '-01').toLocaleDateString('tr-TR', { month: 'long', year: 'numeric' }), td = 'border:1px solid #333;text-align:center;padding:5px 1px;';
  let el = document.getElementById('print-receipt'); if (!el) { el = document.createElement('div'); el.id = 'print-receipt'; document.body.appendChild(el); }
  el.innerHTML = '<style>@page { size: landscape; margin: 10mm; }</style><div style="color:#111;"><div style="font-size:18px;font-weight:800;margin-bottom:10px;">PİLATERİA — ' + lbl + ' Puantaj Cetveli</div>'
    + '<table style="width:100%;border-collapse:collapse;font-size:11px;table-layout:fixed;"><tr><th style="' + td + 'width:16%;text-align:left;padding-left:4px;">Adı Soyadı</th>' + list[0].P.days.map(function(x){ return '<th style="' + td + (x.sun ? 'background:#ddd;' : '') + '">' + x.d + '</th>'; }).join('') + '<th style="' + td + 'width:6%;">Toplam</th></tr>'
    + list.map(function(r){ return '<tr><td style="' + td + 'text-align:left;padding-left:4px;"><b>' + escapeHtml(r.i.name || '') + '</b></td>' + r.P.days.map(function(x){ return '<td style="' + td + (x.sun ? 'background:#ddd;' : '') + '">' + __puantajCell222(x) + '</td>'; }).join('') + '<td style="' + td + 'font-size:13px;"><b>' + r.P.total + '</b></td></tr>'; }).join('') + '</table></div>';
  document.body.classList.add('pl-print-receipt');
  const done = function(){ document.body.classList.remove('pl-print-receipt'); try { const st = el.querySelector('style'); if (st) st.remove(); window.removeEventListener('afterprint', done); } catch(e) {} };
  try { window.addEventListener('afterprint', done); } catch(e) {}
  try { window.print(); } catch(e) {}
  setTimeout(done, 4000);
}
// ========== INSTRUCTOR SALARIES ==========
""")
rep("      <h3 style=\"margin-top:12px;font-size:14px;\">👥 ${monthLabel} — Üye ve Grup Dağılımı</h3>", "      ${__puantajHtml222(inst.id, monthISO, monthLabel)}\n      <h3 style=\"margin-top:14px;font-size:14px;\">👥 ${monthLabel} — Üye ve Grup Dağılımı</h3>")
io.open(P, 'w', encoding='utf-8').write(s)
W = 'sw.js'
w = io.open(W, encoding='utf-8').read()
assert w.count("const CACHE_NAME = 'pilateria-v221-2026-12-24-144';") == 1
w = w.replace("const CACHE_NAME = 'pilateria-v221-2026-12-24-144';", "const CACHE_NAME = 'pilateria-v222-2026-12-25-145';")
io.open(W, 'w', encoding='utf-8').write(w)
print('v222 OK')
