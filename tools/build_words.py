"""Buduje słowniki words/<lang>.js z list frekwencyjnych (hermitdave/FrequencyWords).
Użycie: python tools/build_words.py <katalog_z_plikami_xx.txt> [min_count]
"""
import sys, os, re, json

ALPHA = {
    "pl": "aąbcćdeęfghijklłmnńoóprsśtuwyzźż",
    "en": "abcdefghijklmnopqrstuvwxyz",
    "de": "abcdefghijklmnopqrstuvwxyzäöüß",
    "es": "abcdefghijklmnopqrstuvwxyzáéíóúñü",
    "fr": "abcdefghijklmnopqrstuvwxyzàâæçéèêëîïôœùûüÿ",
}
src = sys.argv[1]
minc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = os.path.join(os.path.dirname(__file__), "..", "words")
for lang, alpha in ALPHA.items():
    ok = re.compile("^[" + alpha + "]{2,}$")
    words = []
    seen = set()
    with open(os.path.join(src, lang + ".txt"), encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split(" ")
            if len(p) != 2: continue
            w, c = p[0].lower(), int(p[1])
            if c < minc: break
            if w in seen or not ok.match(w): continue
            seen.add(w); words.append(w)
    # kolejność = popularność (pierwsze słowa najczęstsze)
    with open(os.path.join(out, lang + ".js"), "w", encoding="utf-8") as f:
        f.write("window.BP_WORDS=window.BP_WORDS||{};window.BP_WORDS[%s]=%s;" % (json.dumps(lang), json.dumps("\n".join(words), ensure_ascii=False)))
    print(lang, len(words), os.path.getsize(os.path.join(out, lang + ".js")))
