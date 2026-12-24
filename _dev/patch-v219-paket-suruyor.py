# -*- coding: utf-8 -*-
# v219 — Kerem 24.12: "üyeler sayfasında bazı üyelerin bir önceki ayda derslerinin sürdüğü yazılıyor bazılarınınki yazmıyor" +
# "Bazı üyelere 2. paket açıyoruz aynı ayda bu koşulda da paket sürüyor yazmalı".
# KÖK: v211 etiketi yalnız (a) bu ayın paketine HİÇ ders yazılmamışken ve (b) önceki paketin bu ay/sonrası tarihli PLANLI dersi varken çıkıyordu.
# YENİ: etiket KALAN HAKKA göre (v181 kanıt/pencere/pay kuralları); 2. paket kayıtları (klon üye / ikiz grup) dahil. Yalnız görünüm — veri yazmaz.
import io

P = 'pilateria.html'
s = io.open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, 'ANCHOR %dx (beklenen %d): %r' % (c, cnt, old[:160])
    s = s.replace(old, new)

rep('<meta name="app-version" content="2026.12.13.141">', '<meta name="app-version" content="2026.12.24.142">')
rep("const APP_VERSION = '2026.12.13.141';", "const APP_VERSION = '2026.12.24.142';")

# liste çiziminde birim-ay hesabı bir kez yapılsın (hız); çizim dışında önbellek yok
rep("""function __pkgMonthsOfUnit181(ownerType, ownerId) {
  const les = {}, rec = {}, pay = {};""", """var __memo219 = null; // v219: yalnız Üyeler listesi çizilirken dolu (aynı birimin ayları tekrar tekrar taranmasın)
function __pkgMonthsOfUnit181(ownerType, ownerId) {
  if (!__memo219) return __pkgMonthsOfUnitRaw219(ownerType, ownerId);
  const k = ownerType + ':' + ownerId;
  return (__memo219[k] || (__memo219[k] = __pkgMonthsOfUnitRaw219(ownerType, ownerId))).slice();
}
function __pkgMonthsOfUnitRaw219(ownerType, ownerId) {
  const les = {}, rec = {}, pay = {};""")

rep("""// Elle düzeltme yazımı (Üyeler hücresi / ödeme penceresi / grup detayı): o anki ilk ders saklanır
""", """// ===== v219 (Kerem 24.12): SÜREN PAKETLER — TEK KAYNAK (Üyeler tablosu, telefon kartları, grup detayı). Yalnız okur, veri yazmaz. =====
// Süren paket = ders hakkı bitmemiş (yapılan + yanan < hak; ⭐ erken kapanan ve payla kapanan hariç — v181 kuralları) paket:
//   • birimin / üyenin bir önceki paketi (kalan ders takvime yazılmamış ya da işaretlenmemiş olsa da; bu ayın paketi başlamış olsa da),
//   • aynı KİŞİNİN 2. paketi (klon üye / ikiz grup): o kaydın bu ay kendi satırı yoksa önceki ayki paketi,
//   • 2. paketin kendi satırında: aynı ayın daha küçük numaralı, hâlâ süren paketi.
// Görüntülenen aydan ÖNCE yapılacak (bugün ya da ileri tarihli) planlı dersler kalan sayılmaz — o aya sarkmıyorlar.
function __runItem219(ot, oid, pm, ay) {
  if (!__memo219) return __runItemRaw219(ot, oid, pm, ay);
  const k = 'run|' + ot + ':' + oid + ':' + pm + ':' + ay; if (!(k in __memo219)) __memo219[k] = __runItemRaw219(ot, oid, pm, ay);
  return __memo219[k] ? Object.assign({}, __memo219[k]) : null;
}
function __runItemRaw219(ot, oid, pm, ay) {
  const c = __carryOfPackage181(ot, oid, pm); if (!c) return null;
  const today = todayISO(), st = ay + '-01';
  const inTime = pm < ay ? c.plannedDates.filter(function(x){ return x >= today && x < st; }).length : 0;
  const left = Math.min(c.carry, c.unscheduled + c.planned - inTime);
  if (!(left > 0)) return null;
  const lastP = c.plannedDates.length ? c.plannedDates[c.plannedDates.length - 1] : '';
  return { key: ot + ':' + oid + ':' + pm, ot: ot, oid: oid, pm: pm, left: left, unsched: Math.min(left, c.unscheduled),
    overdue: c.plannedDates.filter(function(x){ return x < today; }).length, done: c.done, quota: c.quota, dates: c.plannedDates, last: lastP >= st ? lastP : '', no: 0, pre: '' };
}
function runningPkgs219(gid, mid, ay, win) {
  const out = [];
  if (!ay || (!gid && !mid)) return out;
  try {
    const add = function(it, no, pre){ if (!it || out.some(function(o){ return o.key === it.key; })) return; it.no = no || 0; it.pre = pre || ''; out.push(it); };
    const next = (function(){ const p = ay.split('-').map(Number); const x = new Date(p[0], p[1], 1); return x.getFullYear() + '-' + String(x.getMonth() + 1).padStart(2, '0'); })();
    const floor = __carryFloor181(ay);
    if (gid) {
      const g = (state.groups || []).find(function(x){ return x && x.id === gid; });
      if (g) {
        const root = groupPkgRootId(g), gno = function(x){ return (+x.pkgNo) || (x.secondOfGroup ? __pkgNumOfName(x.name) : 0) || 1; };
        const twins = (state.groups || []).filter(function(x){ return x && x.id !== gid && !x.archived && groupPkgRootId(x) === root; });
        const lastPm = function(id){ const ms = __pkgMonthsOfUnit181('group', id).filter(function(k){ return k < ay && k >= floor; }); return ms[ms.length - 1] || ''; };
        const no = function(x, pm){ return (gno(x) > 1 || twins.some(function(y){ return y.id !== x.id && gno(y) > 1 && __pkgMonthsOfUnit181('group', y.id).indexOf(pm) !== -1; })) ? gno(x) : 0; };
        const own = lastPm(gid); if (own) add(__runItem219('group', gid, own, ay), no(g, own));
        twins.forEach(function(x){
          if ((activeGroupRosterForMonth(x, ay) || []).length) { if (gno(x) < gno(g)) add(__runItem219('group', x.id, ay, ay), gno(x)); }
          else { const pm = lastPm(x.id); if (pm) add(__runItem219('group', x.id, pm, ay), gno(x)); }
        });
      }
    }
    const me = mid ? (state.members || []).find(function(x){ return x && x.id === mid; }) : null;
    if (me) {
      const rootId = me.secondOfMember || me.id, mno = function(x){ return x.secondOfMember ? (__pkgNumOfName(x.name) || 2) : 1; };
      const recs = (state.members || []).filter(function(x){ return x && (x.secondOfMember || x.id) === rootId; });
      const no = function(x, pm){ return (mno(x) > 1 || recs.some(function(y){ return y.id !== x.id && mno(y) > 1 && isMemberEnrolledInMonth(y.id, pm); })) ? mno(x) : 0; };
      const put = function(x, u){
        if (!u) return;
        const it = u.kind === 'group' ? __runItem219('group', u.gid, u.month, ay) : __runItem219('member', x.id, u.month, ay);
        const pre = (gid && u.kind === 'individual') ? 'bireysel ' : ((u.kind === 'group' && u.gid !== gid && x.id === mid) ? 'önceki grubunun ' : '');
        add(it, no(x, u.month), pre);
      };
      recs.forEach(function(x){
        if (x.id !== mid && isMemberInactiveInMonth(x, ay)) return; // pasife alınmış 2. paket kaydı: takip edilmez
        if (x.id === mid || !isMemberEnrolledInMonth(x.id, ay)) { put(x, __memberPrevUnit181(x.id, ay)); return; } // kendi satırı olan kayıt kendi satırında yazar
        if (mno(x) < mno(me)) { const u = __memberPrevUnit181(x.id, next); if (u && u.month === ay) put(x, u); } // aynı ayın önceki paketi
      });
    }
    // v211 kuralı korunur: hak dolmuş görünse de önceki paketin bu aya yazılı planlı dersi varsa sürüyor
    const w = win || pkgWindow211(gid ? 'group' : 'member', gid || mid, ay, mid || '');
    if (!w.start && w.prevPm) {
      const k = (gid ? 'group:' + gid : 'member:' + mid) + ':' + w.prevPm;
      if (!out.some(function(o){ return o.key === k; })) out.unshift({ key: k, pm: w.prevPm, left: 0, unsched: 0, overdue: 0, done: 0, quota: 0, dates: [], last: w.prevLast, no: 0, pre: '' });
    }
  } catch(e) {}
  return out.sort(function(a, b){ return a.pm < b.pm ? -1 : (a.pm > b.pm ? 1 : a.no - b.no); });
}
function runText219(it, withLast) {
  const part = function(n, all, some){ return !n ? '' : (n >= it.left ? ', ' + all : ', ' + n + ' tanesi ' + some); };
  return (it.pre || '') + (pkgMonthLabel(it.pm) || it.pm) + (it.no ? ' ' + it.no + '.' : '') + ' paketi sürüyor' + ((withLast && it.last) ? ' (son ders ' + fmtDate(it.last) + ')' : '')
    + (it.left ? ' · ' + it.left + ' ders kaldı' + part(it.unsched, 'takvimde yok', 'takvimde yok') + part(it.overdue, 'işaretlenmemiş', 'işaretlenmemiş') : '');
}
function runTitle219(items) {
  return (items || []).map(function(it){ return (pkgMonthLabel(it.pm) || it.pm) + (it.no ? ' ' + it.no + '.' : '') + ' paketi' + (it.quota ? ': ' + it.done + '/' + it.quota + ' ders yapıldı' : '') + (it.dates.length ? ', planlı: ' + it.dates.slice(0, 8).map(function(x){ return fmtDate(x); }).join(', ') : '') + (it.last ? ' (son ders ' + fmtDate(it.last) + ')' : ''); }).join(' | ');
}
// Üyeler listesinin satırlarına süren paketleri ekler (yalnız ekrandaki satır nesnesi; kayıtlara yazılmaz)
function __attachRunning219(rows, ay) {
  if (!ay) return;
  const own = !__memo219; if (own) __memo219 = {};
  try {
    const gc = {};
    rows.forEach(function(r){
      if (!r || !r.memberId || r.isPartial || r.isEmpty) return;
      const g = r.type === 'group' ? r.groupId : '';
      r.run219 = runningPkgs219(g, r.memberId, ay, r.pkgWin211);
      if (g) { r.grun219 = gc[g] || (gc[g] = runningPkgs219(g, '', ay)); r.mrun219 = r.run219.filter(function(i){ return !r.grun219.some(function(j){ return j.key === i.key; }); }); }
    });
  } catch(e) {} finally { if (own) __memo219 = null; }
}
// Elle düzeltme yazımı (Üyeler hücresi / ödeme penceresi / grup detayı): o anki ilk ders saklanır
""")

rep("""function __mcDates211(w, cls) {
  if (!w) return '';
  if (!w.start && w.prevPm) return '<div class="' + cls + ' mc-prevrun">⏳ ' + (pkgMonthLabel(w.prevPm) || w.prevPm) + ' paketi sürüyor' + (w.prevLast ? ' (son ders ' + fmtDate(w.prevLast) + ')' : '') + '</div>';
  if (!w.start) return""", """function __mcDates211(w, cls, run) {
  if (!w) return '';
  const __r219 = (run || []).map(function(it){ return '<div class="' + cls + ' mc-prevrun">⏳ ' + runText219(it, true) + '</div>'; }).join(''); // v219
  if (!w.start && __r219) return __r219;
  if (!w.start) return""")
rep("""(w.finished ? ' ✓' : '') : '—') + (w.startSrc === 'manual' ? ' ✎' : '') + '</div>';""", """(w.finished ? ' ✓' : '') : '—') + (w.startSrc === 'manual' ? ' ✎' : '') + '</div>' + __r219;""")

# Üyeler tablosu
rep("""    const __prev211 = (!r.pkgStart && monthISO && r.pkgWin211 && r.pkgWin211.prevPm) ? r.pkgWin211 : null;
""", """    // v219: süren paketler (kalan hakka göre; 2. paketler dahil) — bu ayın paketi başlamışsa tarihin altında küçük not
    const __run219 = (monthISO && r.run219) || [];
    const __runDiv219 = __run219.map(it => '<div class="pkg-prevrun" style="color:#8a8573;font-size:12px;line-height:1.35;">⏳ ' + runText219(it) + '</div>').join('');
""")
a = s.index("(monthISO ? (__prev211 ? '<span class=\"pkg-prevrun\"")
b = s.index("'<span class=\"pkg-nolesson\"", a)
s = s[:a] + "(monthISO ? (__runDiv219 ? __runDiv219 : " + s[b:]
rep("""ilk derse geçer">✎</small>' : '')
      : (monthISO ? (__runDiv219""", """ilk derse geçer">✎</small>' : '') + __runDiv219
      : (monthISO ? (__runDiv219""")
a = s.index("      : (__prev211 ? ((pkgMonthLabel(__prev211.prevPm)")
b = s.index("'Bu ayın paketine henüz ders girilmedi');", a)
s = s[:a] + "      : (__run219.length ? 'Bu ayın paketi ilk dersi yazılınca başlar' : " + s[b:]
rep("""title="${__startTitle211} — tıkla:""", """title="${__startTitle211}${__run219.length ? ' — ' + runTitle219(__run219) : ''} — tıkla:""")
rep("""  tb.innerHTML = rows.map((r, idx) => {
    const rowClasses = [];""", """  __attachRunning219(rows, monthISO); // v219
  tb.innerHTML = rows.map((r, idx) => {
    const rowClasses = [];""")

# telefon kartları
rep("""__mcDates211(pkgWindow211('group', r.groupId, monthISO), 'mc-gwin') : '');""", """__mcDates211(pkgWindow211('group', r.groupId, monthISO), 'mc-gwin', r.grun219 || runningPkgs219(r.groupId, '', monthISO)) : '');""")
rep("""${(monthISO && (r.type !== 'group' || r.pkgManual211)) ? __mcDates211(r.pkgWin211, 'mc-dates') : ''}""",
    """${(monthISO && (r.type !== 'group' || r.pkgManual211)) ? __mcDates211(r.pkgWin211, 'mc-dates', r.type === 'group' ? r.mrun219 : r.run219) : (r.mrun219 || []).map(it => '<div class="mc-dates mc-prevrun">⏳ ' + runText219(it, true) + '</div>').join('')}""")

# grup detayı kutusu
rep("""  const __pkgStartShown = monthISO ? __mpStart : g.packageStartDate;""", """  const __pkgStartShown = monthISO ? __mpStart : g.packageStartDate;
  const __gr219 = monthISO ? runningPkgs219(id, '', monthISO) : []; // v219: süren paket(ler)""")
rep("""background:${(__w211 && __w211.prevPm) ? '#f4f1e8' : '#fff3e0'}""", """background:${__gr219.length ? '#f4f1e8' : '#fff3e0'}""")
rep("""${(__w211 && __w211.prevPm)
           ? `<span style="font-weight:600;">⏳ ${pkgMonthLabel(__w211.prevPm) || __w211.prevPm} paketi sürüyor${__w211.prevLast ? ' (son ders ' + fmtDate(__w211.prevLast) + ')' : ''}</span>""", """${__gr219.length
           ? `<span style="font-weight:600;">⏳ ${__gr219.map(it => runText219(it, true)).join('<br>⏳ ')}</span>""")
rep("""         ${__pkStatus211}
""", """         ${__pkStatus211}
         ${__gr219.length ? '<br><span style="color:#8a8573;">⏳ ' + __gr219.map(it => runText219(it, true)).join('<br>⏳ ') + '</span>' : ''}
""")
io.open(P, 'w', encoding='utf-8').write(s)
W = 'sw.js'
w = io.open(W, encoding='utf-8').read()
assert w.count("const CACHE_NAME = 'pilateria-v218-2026-12-13-141';") == 1
w = w.replace("const CACHE_NAME = 'pilateria-v218-2026-12-13-141';", "const CACHE_NAME = 'pilateria-v219-2026-12-24-142';")
io.open(W, 'w', encoding='utf-8').write(w)
print('v219 OK')
