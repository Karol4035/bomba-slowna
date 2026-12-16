"""Buduje słowniki gry.

  words/<lang>.js          – ~80 tys. najpopularniejszych słów (do losowania sylab)
  words/<lang>/<n>.txt     – pełny słownik podzielony na 512 kubełków (hash FNV-1a),
                             gra pobiera tylko kubełek ze sprawdzanym słowem

Źródła (pliki w <katalog>):
  <lang>.txt     – listy frekwencyjne hermitdave/FrequencyWords (xx_full.txt), "słowo liczba"
  slowa.txt      – słownik SJP.PL do gier słownych (polski), https://sjp.pl/sl/growy/
  odm.txt        – słownik odmian SJP.PL (z nazwami własnymi), https://sjp.pl/sl/odmiany/
  en_dict.txt    – dwyl/english-words words_alpha.txt (angielski)

Użycie: python tools/build_words.py <katalog>
"""
import sys, os, re, json, shutil

BUCKETS = 512
ALPHA = {
    "pl": "aąbcćdeęfghijklłmnńoóprsśtuwyzźżqvx",
    "en": "abcdefghijklmnopqrstuvwxyz",
    "de": "abcdefghijklmnopqrstuvwxyzäöüß",
    "es": "abcdefghijklmnopqrstuvwxyzáéíóúñü",
    "fr": "abcdefghijklmnopqrstuvwxyzàâæçéèêëîïôœùûüÿ",
}
DICT_FILES = {"pl": "slowa.txt", "en": "en_dict.txt"}
# dodatkowo: pełny słownik odmian SJP.PL (zawiera też nazwy własne: miasta, państwa, imiona…)
EXTRA_ODM = {"pl": "odm.txt"}
PROMPT_WORDS = 80000


def fnv(w):
    h = 0x811C9DC5
    for ch in w:  # wszystkie znaki są w BMP, więc = jednostki UTF-16 jak w JS
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return h


src = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words")

for lang, alpha in ALPHA.items():
    ok = re.compile("^[" + alpha + "]+$")

    # 1) lista frekwencyjna
    freq = []
    seen = set()
    with open(os.path.join(src, lang + ".txt"), encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split(" ")
            if len(p) != 2:
                continue
            w, c = p[0].lower(), int(p[1])
            if c < 3:
                break
            if w in seen or len(w) < 2 or not ok.match(w):
                continue
            seen.add(w)
            freq.append(w)

    # 2) słownik do sprawdzania
    if lang in DICT_FILES:
        words = set()
        with open(os.path.join(src, DICT_FILES[lang]), encoding="utf-8") as f:
            for line in f:
                w = line.strip().lower()
                if len(w) >= 2 and ok.match(w):
                    words.add(w)
        if lang in EXTRA_ODM:
            with open(os.path.join(src, EXTRA_ODM[lang]), encoding="utf-8") as f:
                for line in f:
                    for w in line.strip().split(", "):
                        w = w.strip().lower()
                        if len(w) >= 2 and ok.match(w):  # pomija formy wielowyrazowe
                            words.add(w)
        prompt_src = [w for w in freq if w in words][:PROMPT_WORDS]
    else:
        # brak prawdziwego słownika: lista frekwencyjna, krótkie słowa tylko popularne
        words = set()
        for i, w in enumerate(freq):
            if len(w) < 3 or (len(w) == 3 and i >= 10000) or (len(w) == 4 and i >= 50000):
                continue
            words.add(w)
        prompt_src = [w for w in freq if w in words][:PROMPT_WORDS]

    with open(os.path.join(out, lang + ".js"), "w", encoding="utf-8") as f:
        f.write("window.BP_WORDS=window.BP_WORDS||{};window.BP_WORDS[%s]=%s;" % (
            json.dumps(lang), json.dumps({"size": len(words), "buckets": BUCKETS, "top": "\n".join(prompt_src)}, ensure_ascii=False)))

    d = os.path.join(out, lang)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    buckets = [[] for _ in range(BUCKETS)]
    for w in words:
        buckets[fnv(w) % BUCKETS].append(w)
    for i, b in enumerate(buckets):
        with open(os.path.join(d, "%d.txt" % i), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(sorted(b)))
    print(lang, "słownik:", len(words), "sylaby z:", len(prompt_src))
