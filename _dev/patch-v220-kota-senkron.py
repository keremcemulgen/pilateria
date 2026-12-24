# -*- coding: utf-8 -*-
# v220 — Kerem 24.12: "tam tarama yap ... başka hata varsa onları da gider ... mevcut ders kayıtları, veriler herhangi bir kotaya takılmasın"
# 1) KOTA (iPhone ~2,5M karakter): ana kayıt ('pilateria') 18.10'da 691K, 07.12'de 1,08M; ayda ~180K büyüyor. Bütçenin %60'ını geçince ana kayıt da
#    PLZ ile sıkıştırılır (~10–20 kat). Eşiğin altında biçim AYNEN (düz JSON). Okuyan her yer __pilLiveGet220 ile çözer.
# 2) SENKRON: v212'de yanlış bağlanan else — her başarılı gönderimden sonra 15 sn'de bir boş gönderim kuruluyordu (pil; __sbLastPushAt tazelendiği için
#    ortaktan gelen tazeleme de ara sıra atlanıyordu). Yeniden deneme artık yalnız gönderim BAŞARISIZSA.
# 3) Bulut istekleri parçalı: silme 100'er, yazma 500'er (adres/gövde sınırına takılmasın).
# 4) Hızlı sayfa geçişinde atlanan animasyon "Beklenmedik bir hata oluştu" uyarısı çıkarmaz.
import io
P = 'pilateria.html'
s = io.open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, 'ANCHOR %dx (beklenen %d): %r' % (c, cnt, old[:160])
    s = s.replace(old, new)

rep('<meta name="app-version" content="2026.12.24.142">', '<meta name="app-version" content="2026.12.24.143">')
rep("const APP_VERSION = '2026.12.24.142';", "const APP_VERSION = '2026.12.24.143';")

# --- 1) ana kayıt sıkıştırma
rep("""function load() {
  let raw = '';
""", """// ===== v220: ANA KAYIT DEPOSU — düz JSON; platform bütçesinin %60'ını geçince PLZ sıkıştırılmış. Okuma/yazma yalnız bu üç yardımcıdan. =====
function __pilLiveUnpack220(v) {
  if (!v || String(v).slice(0, 5) !== 'PLZ1:') return v || '';
  if (!__PLZ_MARK) __PLZ_MARK = 'PLZ1:'; // açılışta load() codec satırından ÖNCE çalışır (var henüz atanmamış)
  return __plzDecompress(v);
}
function __pilLiveGet220() { return __pilLiveUnpack220(localStorage.getItem('pilateria')); } // düz JSON metni ('' = yok)
function __pilLivePack220(json, force) {
  try {
    if (!force && json.length <= __pilLsBudget203() * 0.6) return json;
    const z = __plzCompress(json);
    if (z.length < json.length && __plzDecompress(z) === json) return z; // çözülünce birebir aynı değilse ASLA yazılmaz
  } catch(e) {}
  return json;
}
function load() {
  let raw = '';
""")
rep("""  try {
    const s = JSON.parse(raw);
    if (!s || typeof s !== 'object' || !Array.isArray(s.members)) {""", """  try {
    const s = JSON.parse(__pilLiveUnpack220(raw)); // v220
    if (!s || typeof s !== 'object' || !Array.isArray(s.members)) {""")
rep("__plzCompress(raw.substring(0, 100000))); // v204", "raw.slice(0, 5) === 'PLZ1:' ? raw : __plzCompress(raw.substring(0, 100000))); // v204 · v220: sıkıştırılmış ana kayıt kesilmeden saklanır")
rep("""    try { const __old203 = (localStorage.getItem('pilateria') || '').length; if (__json203.length > __old203) __pilLsMakeRoom203(__json203.length - __old203, 'pilateria'); } catch(e) {}""",
    """    const __live220 = __pilLivePack220(__json203); // v220: büyükse sıkıştırılmış
    try { const __old203 = (localStorage.getItem('pilateria') || '').length; if (__live220.length > __old203) __pilLsMakeRoom203(__live220.length - __old203, 'pilateria'); } catch(e) {}""")
rep("    localStorage.setItem('pilateria', __json203);", "    localStorage.setItem('pilateria', __live220);")
rep("""          try { const __j = JSON.stringify(state); __pilLsMakeRoom203(__j.length, 'pilateria'); } catch(_) {}""",
    """          const __j = __pilLivePack220(JSON.stringify(state), true); // v220: kota yolunda her zaman sıkıştır
          try { __pilLsMakeRoom203(__j.length, 'pilateria'); } catch(_) {}""")
rep("          localStorage.setItem('pilateria', JSON.stringify(state));", "          localStorage.setItem('pilateria', __j);")
rep("""      const __cur = localStorage.getItem('pilateria');
      if (__cur) __pilBackupSet('pilateria_pre_pull_backup'""", """      const __cur = __pilLiveGet220();
      if (__cur) __pilBackupSet('pilateria_pre_pull_backup'""")
rep("const __cur = __shrink.length ? localStorage.getItem('pilateria') : null;", "const __cur = __shrink.length ? __pilLiveGet220() : null;")
rep("    const cur = localStorage.getItem('pilateria');\n", "    const cur = __pilLiveGet220();\n")
rep("__pilPreCloudRing(localStorage.getItem('pilateria'));", "__pilPreCloudRing(__pilLiveGet220());")
rep("try { const __cur = localStorage.getItem('pilateria'); if (__cur) __pilBackupSet('pilateria_mass_delete_backup'", "try { const __cur = __pilLiveGet220(); if (__cur) __pilBackupSet('pilateria_mass_delete_backup'", 2)
rep("    localStorage.setItem('pilateria', b.state);", "    { const __z220 = __pilLivePack220(String(b.state)); __pilLsMakeRoom203(__z220.length, 'pilateria'); localStorage.setItem('pilateria', __z220); }")

# --- 2) yeniden deneme yalnız başarısızlıkta
rep("""  if (okAll && __lesChanged212) { try { __sbScheduleLessonRecount212(); } catch(e) {} } // v212: silme/eklemeden sonra bulut SUNUCUDAN yeniden sayılır (bayat sayaç "EKSİK" demesin)
  else { clearTimeout""", """  if (okAll && __lesChanged212) { try { __sbScheduleLessonRecount212(); } catch(e) {} } // v212: silme/eklemeden sonra bulut SUNUCUDAN yeniden sayılır (bayat sayaç "EKSİK" demesin)
  if (!okAll) { clearTimeout""")

# --- 3) parçalı istekler
rep("""if (ups.length) { const r = await sbClient.from(t).upsert(ups); if (r.error)""", """if (ups.length) { let r = {}; for (let i = 0; i < ups.length && !r.error; i += 500) r = (await sbClient.from(t).upsert(ups.slice(i, i + 500))) || {}; if (r.error)""")
rep("""if (dels.length) { const r2 = await sbClient.from(t).delete().in('id', dels); if (r2.error)""", """if (dels.length) { let r2 = {}; for (let i = 0; i < dels.length && !r2.error; i += 100) r2 = (await sbClient.from(t).delete().in('id', dels.slice(i, i + 100))) || {}; if (r2.error)""")

# --- 4) atlanan sayfa geçiş animasyonu hata değildir
rep("document.startViewTransition(function(){ _sp(p); }); }catch(e)", "var vt=document.startViewTransition(function(){ _sp(p); }); [vt&&vt.ready,vt&&vt.finished].forEach(function(q){ if(q&&q.catch) q.catch(function(){}); }); }catch(e)")
io.open(P, 'w', encoding='utf-8').write(s)
W = 'sw.js'
w = io.open(W, encoding='utf-8').read()
assert w.count("const CACHE_NAME = 'pilateria-v219-2026-12-24-142';") == 1
w = w.replace("const CACHE_NAME = 'pilateria-v219-2026-12-24-142';", "const CACHE_NAME = 'pilateria-v220-2026-12-24-143';")
io.open(W, 'w', encoding='utf-8').write(w)
print('v220 OK')
