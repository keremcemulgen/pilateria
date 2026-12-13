# -*- coding: utf-8 -*-
# v218 — Kerem 13.12: "Hocalara hazırlanan ders rapor mesajında üye isimleri kaldırılsın sadece saat yazsin"
# Takvim › 📋 Hoca Ders Raporu (openDayReport): hocaya giden mesajın ders satırı "• 10:00 — <grup/üye adı> (N kişi) ⭐" → "• 10:00".
# Yalnız mesaj metni değişir; veri, ders seçimi (yanan/iptal hariç), saat sırası, selamlama/kapanış ve ekrandaki hoca-atanmamış uyarısı aynen.
import io

P = 'pilateria.html'
s = io.open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, 'ANCHOR %dx (beklenen %d): %r' % (c, cnt, old[:160])
    s = s.replace(old, new)

rep('<meta name="app-version" content="2026.11.03.140">', '<meta name="app-version" content="2026.12.13.141">')
rep("const APP_VERSION = '2026.11.03.140';", "const APP_VERSION = '2026.12.13.141';")
rep("""    const lines = items.map(l => {
      const label = l.groupId ? groupNameForMonth(l.groupId, l.packageMonth || String(l.date||'').slice(0,7)) : ((l.memberIds||[]).map(memberName).join(', ') || '(boş)');
      const last = isLastLessonOfPackage(l) ? ' ⭐ (paketin son dersi)' : '';
      return `• ${l.time} — ${label} (${(l.memberIds||[]).length} kişi)${last}`;
    });""", """    const lines = items.map(l => `• ${l.time}`); // v218 (Kerem 13.12): hoca mesajında yalnız saat — üye/grup adı, kişi sayısı yok""")
io.open(P, 'w', encoding='utf-8').write(s)
W = 'sw.js'
w = io.open(W, encoding='utf-8').read()
assert w.count("const CACHE_NAME = 'pilateria-v217-2026-11-03-140';") == 1
w = w.replace("const CACHE_NAME = 'pilateria-v217-2026-11-03-140';", "const CACHE_NAME = 'pilateria-v218-2026-12-13-141';")
io.open(W, 'w', encoding='utf-8').write(w)
print('v218 OK')
