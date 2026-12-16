# Bomba Słowna (2–4 graczy, online bez serwera)

Wpisz słowo zawierające sylabę z bomby, zanim wybuchnie. Kto straci wszystkie życia, odpada.
Słowo z każdą literą alfabetu (pasek na dole) = +1 życie (max 3).

## Jak zagrać z kolegą
1. Wrzuć cały folder (`index.html` + `words/`) na darmowy hosting, np. **GitHub Pages** lub **Netlify Drop** (app.netlify.com/drop).
2. Otwórz stronę → wpisz nick → **Stwórz pokój**.
3. Wyślij koledze **link** (albo 5-znakowy kod) — on wpisuje nick i klika **Dołącz**.
4. Host wybiera język i ustawienia → **Start gry**.

Połączenie idzie bezpośrednio między przeglądarkami (WebRTC / PeerJS) — nie potrzebujesz własnego serwera.
Możesz też po prostu wysłać koledze cały folder i każdy otwiera `index.html` u siebie (wtedy podajesz mu kod pokoju).

Języki: polski, angielski, niemiecki, hiszpański, francuski.
Słowniki zbudowane skryptem `tools/build_words.py`:
- polski: **Słownik SJP.PL – wersja do gier słownych + słownik odmian (z nazwami własnymi)** (https://sjp.pl, licencja GPL 2 / CC BY 4.0),
- angielski: dwyl/english-words,
- niemiecki, hiszpański, francuski: listy frekwencyjne hermitdave/FrequencyWords.

Uwaga: strona musi być otwarta przez http (GitHub Pages albo `server.js`), nie jako plik z dysku.

## Gra w sieci lokalnej (serwer na twoim komputerze)
1. Kliknij dwukrotnie `start-serwer.bat` (albo `node server.js`). Wymaga Node.js.
2. Okno pokaże adres, np. `http://10.7.110.20:3000`. Ty i koledzy w tej samej sieci wchodzicie na ten adres.
3. Nie zamykaj okna serwera podczas gry.
