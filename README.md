# marcelbialas.dev

Strona z projektami Marcela Białasa (GitHub Pages, czysty HTML/CSS/JS, bez cookies i analityki).

## Struktura
- `index.html` – lista projektów + formularz kontaktowy
- `kilo/` – podstrona KILO, `kilo/polityka-prywatnosci/` (URL do App Store Connect), `kilo/kontakt/` (Support URL)
- `rocktastic/` (PL) i `rocktastic/en/` (EN) – podstrony gry Rocktastic (opis, polityka prywatności, kontakt) z przełącznikiem języka; teksty w `ROCKTASTIC` w `tools/build.py`, polityka w `content/rocktastic-polityka-prywatnosci.md` i `content/rocktastic-privacy-policy.md`
- `polityka-prywatnosci/` – polityka samej strony
- `assets/` – style, skrypt (motyw + formularz), czcionki (lokalnie), ikony
- `content/` – teksty polityk w Markdown
- `tools/build.py` – generuje wszystkie strony HTML

## Zmiany
Edytuj `tools/build.py` (projekty) lub `content/*.md` (polityki), potem:

    python3 tools/build.py

Polityka KILO kopiuje się automatycznie z `../flutter_aplication_1/assets/legal/polityka_prywatnosci.md`.

## Formularz
Klucz Web3Forms wpisz w `assets/site.js` (`WEB3FORMS_KEY`). Bez klucza formularz otwiera program pocztowy.
Ochrona przed spamem: ukryte pole-pułapka, minimalny czas wypełnienia, limit 1 wiadomość / 2 min, limit linków, hCaptcha.
