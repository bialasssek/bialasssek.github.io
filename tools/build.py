#!/usr/bin/env python3
"""Buduje wszystkie strony HTML marcelbialas.dev.

Uruchom z folderu strony:   python3 tools/build.py

- Nowy projekt: dopisz go do PROJECTS (i ewentualnie jego politykę w content/).
- Polityka KILO jest kopiowana z aplikacji (assets/legal/polityka_prywatnosci.md),
  jeśli folder aplikacji leży obok – dzięki temu strona i aplikacja mają ten sam tekst.
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = 'https://bialasssek.github.io'   # zmień po kupnie domeny, np. https://marcelbialas.dev
EMAIL = 'marcelbialas.dev@gmail.com'
GITHUB = 'https://github.com/bialasssek'
# Google Search Console → Dodaj usługę → Prefiks URL → weryfikacja „Tag HTML”:
# wklej tu samą wartość content="…" z podanego tagu, potem python3 tools/build.py i push.
GOOGLE_VERIFICATION = 'wufdf_UZYuAIcdJoUpOuRuRx1O-GHu9gUXbhOLMCvv8'
# Twoje profile – Google łączy je ze stroną (dopisz LinkedIn, Instagram itd.)
SAME_AS = [GITHUB, 'https://marcelbialasdev.itch.io']
APP_POLICY = ROOT.parent / 'flutter_aplication_1' / 'assets' / 'legal' / 'polityka_prywatnosci.md'

# ---------------------------------------------------------------- ikony
ICONS = {
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'back': '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    'gamepad': '<path d="M7 8h10a4 4 0 0 1 4 4v3a3 3 0 0 1-5.4 1.8L14.5 15h-5l-1.1 1.8A3 3 0 0 1 3 15v-3a4 4 0 0 1 4-4zM8 11v3M6.5 12.5h3"/><circle cx="15.5" cy="12" r=".8"/><circle cx="17.5" cy="13.5" r=".8"/>',
    'ext': '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'shield': '<path d="M12 3 4 6v6c0 4.5 3.4 8 8 9 4.6-1 8-4.5 8-9V6z"/>',
    'code': '<path d="m8 8-4 4 4 4M16 8l4 4-4 4"/>',
    'apple': '<path d="M16 3c-1.2.1-2.5.8-3.2 1.8-.7.8-1.2 2-1 3.2 1.3 0 2.5-.7 3.3-1.7.7-.9 1.1-2.1.9-3.3zM19.5 16.8c-.5 1.1-.8 1.6-1.4 2.6-.9 1.4-2.2 3.1-3.8 3.1-1.4 0-1.8-.9-3.7-.9s-2.3.9-3.7.9c-1.6 0-2.8-1.6-3.7-3-2.5-3.9-2.8-8.4-1.2-10.8 1.1-1.7 2.9-2.7 4.6-2.7s2.8.9 4.2.9c1.4 0 2.2-.9 4.2-.9 1.5 0 3.1.8 4.2 2.2-3.7 2-3.1 7.3.3 8.6z"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    'moon': '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    'plan': '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9h16M9 13h6M9 16h4"/>',
    'trend': '<path d="m3 17 6-6 4 4 8-8M15 7h6v6"/>',
    'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    'grid': '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    'flame': '<path d="M12 3c1 3 4 5 4 9a4 4 0 0 1-8 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 0-8z"/>',
    'import': '<path d="M12 3v12M7 10l5 5 5-5M4 21h16"/>',
    'rocket': '<path d="M5 15c-1.5 1.3-2 4-2 6 2 0 4.7-.5 6-2M9 18l-3-3c1-4 4.5-9.5 12-12 0 0 .5 6.5-9 15z"/><circle cx="15" cy="9" r="1.6"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    'scope': '<path d="m4 14 12-6 2 4-12 6zM16 8l3-1.5 2 4-3 1.5M10 17l-2 4M12 16l2 5"/>',
    'book': '<path d="M4 5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2zM4 20a2 2 0 0 0 2 1h13M9 8h6"/>',
    'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.5-3.5 3.2-5.5 6.5-5.5s6 2 6.5 5.5M16 4.8a3.5 3.5 0 0 1 0 6.4M18.5 14.8c1.7.8 2.8 2.6 3 5.2"/>',
    'lang': '<path d="M4 5h9M8.5 3v2c0 4-2.2 7.5-5 9M6 9c1 2.3 3 4 5.5 5M13 21l4-10 4 10M14.5 17.5h5"/>',
    'sound': '<path d="M4 9v6h4l5 4V5L8 9zM16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
    'spark': '<path d="M12 3c.5 4.5 2 6.5 6.5 7-4.5.5-6 2.5-6.5 7-.5-4.5-2-6.5-6.5-7C10 9.5 11.5 7.5 12 3zM19 15c.2 1.8.8 2.6 2.5 2.8-1.7.2-2.3 1-2.5 2.7-.2-1.7-.8-2.5-2.5-2.7 1.7-.2 2.3-1 2.5-2.8z"/>',
    'github': '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
}


def icon(name, cls='i'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


# ---------------------------------------------------------------- projekty
PROJECTS = [
    {
        'slug': 'kilo',
        'name': 'KILO',
        'icon': 'assets/kilo-icon.png',
        'platform': 'iPhone · v1.0.0',
        'status': ('Dostępne w App Store', 'ok'),
        'updated': '1.12.2026',
        'short': 'Polski dziennik treningu siłowego z planem dopasowanym do Ciebie i automatyczną '
                 'progresją. Działa w 100% offline, bez konta i bez reklam.',
        'lead': 'Aplikacja do treningu siłowego po polsku: układa plan, podpowiada ciężar na każdą '
                'serię i pilnuje progresji – a wszystkie dane zostają na Twoim telefonie.',
        'tags': ['Flutter', 'SwiftUI', 'WidgetKit', 'Live Activities'],
        'app_store': 'https://apps.apple.com/pl/app/kilo-dziennik-si%C5%82owni/id6841328548',
        'facts': [('Wersja', '1.0.0'), ('Platforma', 'iPhone, iOS 15+'), ('Język', 'polski'),
                  ('Cena', 'darmowa'), ('Licencja', 'Proprietary')],
        'about': [
            'KILO powstało z prostej potrzeby: dziennik treningowy, który nie tylko zapisuje serie, '
            'ale też mówi, co zrobić na następnym treningu. Zamiast arkusza i zgadywania – konkretny '
            'ciężar, liczba powtórzeń i zapas na każdą serię.',
            'Aplikacja działa bez konta i bez internetu. Nie ma reklam ani analityki – Twoje treningi, '
            'pomiary i zdjęcia nie opuszczają telefonu.',
        ],
        'features': [
            ('plan', 'Plan w 2 minuty', 'Kreator dobiera dni, staż i priorytety mięśni, a potem rozpisuje serie na każdą partię.'),
            ('trend', 'System progresji KILO', 'Podpowiada ciężar i powtórzenia na podstawie poprzednich treningów i zapasu (RIR).'),
            ('flame', 'Rozgrzewka i deload', 'Wylicza serie rozgrzewkowe i przypomina o lżejszym tygodniu, gdy przychodzi pora.'),
            ('lock', 'Ekran blokady', 'Timer przerwy w Dynamic Island i na ekranie blokady: +15 s, pomiń, zalicz serię.'),
            ('grid', 'Widżety', 'Tydzień treningowy, cel i ostatni rekord na ekranie głównym i blokady.'),
            ('import', 'Import i Apple Health', 'Przenieś historię z Hevy lub Strong, zapisuj treningi i wagę w Zdrowiu.'),
        ],
    },
    {
        # Gra webowa: podstrony po polsku i angielsku (ROCKTASTIC niżej), polityka w content/rocktastic-*.md
        'slug': 'rocktastic',
        'name': 'Rocktastic',
        'icon': 'assets/rocktastic-icon.png',
        'platform': 'Web · iPhone',
        'status': ('Online', 'ok'),
        'short': 'Codzienna gra geograficzna: leć rakietą z Księżyca na Ziemię, odpowiadając na 6 pytań '
                 'na globusie bez nazw. Każde pytanie ma wiele poprawnych krajów – im rzadszy poprawny '
                 'wybór, tym więcej paliwa.',
        'tags': ['Next.js', 'TypeScript', 'Supabase', 'MapLibre GL', 'Claude'],
        'url': 'https://rocktastic.vercel.app',
        'app_store': 'https://apps.apple.com/pl/app/rocktastic/id6842090012',
        'itch': 'https://marcelbialasdev.itch.io/rocktastic',
        'pages': ('', 'polityka-prywatnosci/', 'kontakt/', 'en/', 'en/privacy/', 'en/contact/'),
    },
]

# ---------------------------------------------------------------- Rocktastic (PL + EN)
# Kolory poziomów rzadkości – te same co w grze (app/lib/rarity.ts)
RT_TIERS = [('#cdd5e4', 1), ('#2ce6c5', 2), ('#59d5fb', 3), ('#ffc857', 4), ('#ff8a3d', 5)]

ROCKTASTIC = {
    'pl': {
        'path': 'rocktastic/index.html',
        'title': 'Rocktastic – codzienna gra geograficzna – Marcel Białas',
        'platform': 'Web · gra przeglądarkowa',
        'status': 'Online',
        'store_pill': 'W App Store',
        'app_store': 'App Store',
        'link_itch': 'Rocktastic na itch.io',
        'daily': 'Nowe pytania codziennie',
        'updated': 'Aktualizacja: 3.12.2026',
        'play': 'Zagraj teraz',
        'pages': {'about': 'rocktastic/', 'privacy': 'rocktastic/polityka-prywatnosci/',
                  'contact': 'rocktastic/kontakt/'},
        'tabs': [('Opis projektu', 'about'), ('Polityka prywatności', 'privacy'), ('Zgłoś błąd / kontakt', 'contact')],
        'anchors': ['opis', 'jak-to-dziala', 'technologie'],
        'policy_file': 'rocktastic-polityka-prywatnosci.md',
        'policy_title': 'Polityka prywatności – Rocktastic',
        'policy_desc': 'Polityka prywatności gry Rocktastic: jakie dane zapisuje gra, po co i jakie masz prawa.',
        'contact_title': 'Kontakt i wsparcie – Rocktastic',
        'contact_desc': 'Wsparcie gry Rocktastic: zgłoś błąd, zaproponuj funkcję lub pytanie, napisz do mnie.',
        'contact_h': 'Zgłoś błąd lub pomysł',
        'contact_intro': 'Coś nie działa w Rocktastic, pytanie ma błąd albo masz pomysł na funkcję? Opisz, co się '
                         'stało – najlepiej z nazwą przeglądarki lub modelem telefonu i numerem misji.',
        'contact_btn': 'Kontakt',
        'link_privacy': 'Polityka prywatności',
        'about_h': 'O grze',
        'about': [
            'Rocktastic to codzienna gra geograficzna w duchu Wordle, z jednym twistem: każde pytanie '
            '(„Kliknij kraj, przez który płynie Dunaj”) ma 5–15 poprawnych odpowiedzi, a nagradzany jest '
            'wybór, na który nikt inny nie wpadł. Paliwo rakiety zależy od rzadkości poprawnej odpowiedzi. '
            'Jest pięć poziomów, od Zwykłego do ROCKTASTIC, liczonych na żywo z odpowiedzi wszystkich graczy. '
            'Zbierz w 6 pytaniach dość paliwa, by wylądować na Ziemi; ocena lądowania zależy od sumy.',
            'Gracze wskazują kraje na globusie 3D bez żadnych napisów. W razie potrzeby można kupić '
            '„teleskopy”: teren, nazwy państw albo „zaćmienie Ziemi”, które zaciemnia globus poza kręgiem '
            'z poprawną odpowiedzią. Druga edycja, Europa, to płaska mapa 2D z pytaniami o stolice. '
            'Pamiętnik Astronauty wygląda jak notatnik z otwieraną okładką 3D. Pokazuje ostatnie 5 dni '
            '(wszystkie do zagrania), punktację każdej odpowiedzi według poziomów oraz odznaki brązowe, '
            'srebrne i złote. Pojedynki na żywo pozwalają zagrać ze znajomymi 5 rund przez kod zaproszenia, '
            'z zegarem jak w GeoGuessrze.',
            'Nowe pytania co noc o 23:59 pisze zaplanowany agent Claude w chmurze. Bierze losowe wskazówki '
            'z bazy TriviaQA, z motywu każdej tworzy nowe pytanie z zestawem krajów (po polsku i angielsku) '
            'i układa odpowiedzi od oczywistych do zaskakujących. Skrypt walidujący sprawdza każde pytanie '
            'przed publikacją.',
            'Rocktastic jest też dostępny na iPhone’a w App Store oraz na itch.io. Wersja na iOS jest tak samo '
            'dopracowana jak wersja webowa: te same codzienne misje, edycje Świat i Europa, teleskopy, '
            'Pamiętnik Astronauty i pojedynki na żywo – zaproszenia do pojedynków też działają.',
        ],
        'features': [
            ('rocket', 'Codzienna misja', '6 pytań, każde z wieloma poprawnymi krajami. Punktacja za rzadkość w 5 poziomach, liczona na żywo z odpowiedzi wszystkich graczy.'),
            ('globe', 'Globus i mapa', 'Globus 3D w edycji Świat i płaska mapa 2D w edycji Europa, z pytaniami o stolice.'),
            ('scope', 'Teleskopy', 'Podpowiedzi: teren, nazwy państw albo krąg „zaćmienia Ziemi” liczony na serwerze, bez zdradzania odpowiedzi.'),
            ('book', 'Pamiętnik Astronauty', 'Otwierana okładka 3D, ostatnie 5 dni do zagrania, punktacja według poziomów i odznaki.'),
            ('users', 'Pojedynki na żywo', 'Kod zaproszenia, tymczasowe pseudonimy i zegar jak w GeoGuessrze – bez serwera gry.'),
            ('lang', 'Dwa języki', 'Polski i angielski, z przełącznikiem języka i przetłumaczonymi nazwami na mapie.'),
            ('sound', 'Dźwięk z kodu', 'Delikatne dźwięki syntezowane przez Web Audio API, bez plików audio.'),
            ('spark', 'Pytania od AI', 'Zaplanowany agent Claude + wskazówki z TriviaQA + automatyczna walidacja.'),
            ('apple', 'Na iPhonie', 'Aplikacja w App Store, tak samo dobra jak wersja webowa, z działającymi zaproszeniami do pojedynków.'),
        ],
        'how_h': 'Jak to działa',
        'how': [
            'Rzadkość liczy PostgreSQL: udział każdego kraju we wszystkich wyborach graczy, łączony '
            'z szacowanym udziałem startowym, dopóki nie spłyną prawdziwe dane. Każde pytanie ma gwarantowaną '
            'co najmniej jedną odpowiedź ROCKTASTIC (+5).',
            'Podpowiedź „zaćmienie Ziemi” powstaje w bazie danych: deterministyczny, przesunięty krąg wokół '
            'losowego, nieoczywistego poprawnego kraju. Do przeglądarki trafia tylko środek i promień.',
            'Pojedynek nie ma serwera gry. Rundy prowadzi przeglądarka twórcy pokoju przez kanał Realtime, '
            'a odpowiedzi ocenia funkcja bazy danych tylko do odczytu, która niczego nie zapisuje.',
        ],
        'stack_h': 'Technologie',
        'stack': [
            ('Frontend', 'Next.js 16 (App Router, trasy <code>/en</code> i <code>/pl</code>), React 19, TypeScript, Tailwind CSS 4'),
            ('Mapy', 'MapLibre GL (rzut globusa i Mercatora), dane Natural Earth przygotowane w mapshaperze'),
            ('Backend', 'Supabase (PostgreSQL). Cała logika gry działa w funkcjach bazy, a tabele chroni Row Level '
                        'Security, więc przeglądarka nie widzi poprawnych odpowiedzi przed udzieleniem własnej.'),
            ('Multiplayer', 'Supabase Realtime (kanały broadcast i presence)'),
            ('Treści', 'Zaplanowany agent Claude w chmurze, zbiór TriviaQA (Hugging Face), skrypt walidujący i publikujący w Node.js'),
            ('Dźwięk', 'Web Audio API – wszystkie dźwięki generowane w kodzie'),
            ('Hosting', 'Vercel + Supabase, w całości na darmowych planach'),
        ],
        'all_tags': ['Next.js', 'React', 'TypeScript', 'Tailwind CSS', 'Supabase', 'PostgreSQL', 'Realtime',
                     'MapLibre GL', 'Web Audio API', 'i18n', 'pipeline AI', 'game design'],
        'links_h': 'Linki do projektu',
        'link_play': 'Zagraj w Rocktastic',
        'link_contact': 'Zgłoś błąd lub pomysł',
        'facts_h': 'Informacje',
        'facts': [('Status', 'online'), ('Platforma', 'przeglądarka, iPhone, itch.io'), ('Edycje', 'Świat, Europa'),
                  ('Języki', 'polski, angielski'), ('Cena', 'darmowa'), ('Pierwotna nazwa', 'Odlot')],
        'ask': 'Zadaj pytanie',
        'showcase_label': 'Rocktastic: przykładowe pytanie i poziomy rzadkości odpowiedzi',
        'tagline': 'Z Księżyca na Ziemię w 6 pytaniach. Im rzadsza poprawna odpowiedź, tym więcej paliwa.',
        'q_no': 'Pytanie 2 / 6',
        'question': 'Kliknij kraj, przez który płynie Dunaj',
        'answers': [('Niemcy', 'Zwykły'), ('Austria', 'Niezwykły'), ('Serbia', 'Rzadki'),
                    ('Chorwacja', 'Imponujący'), ('Bułgaria', 'ROCKTASTIC')],
        'fuel': 'paliwa',
    },
    'en': {
        'path': 'rocktastic/en/index.html',
        'title': 'Rocktastic – a daily geography game – Marcel Białas',
        'platform': 'Web · browser game',
        'status': 'Live',
        'store_pill': 'On the App Store',
        'app_store': 'App Store',
        'link_itch': 'Rocktastic on itch.io',
        'daily': 'New questions every day',
        'updated': 'Updated: Dec 3, 2026',
        'play': 'Play now',
        'pages': {'about': 'rocktastic/en/', 'privacy': 'rocktastic/en/privacy/',
                  'contact': 'rocktastic/en/contact/'},
        'tabs': [('Overview', 'about'), ('Privacy policy', 'privacy'), ('Report a bug / contact', 'contact')],
        'anchors': ['overview', 'how-it-works', 'built-with'],
        'policy_file': 'rocktastic-privacy-policy.md',
        'policy_title': 'Privacy Policy – Rocktastic',
        'policy_desc': 'Rocktastic privacy policy: what data the game stores, why, and what your rights are.',
        'contact_title': 'Contact and support – Rocktastic',
        'contact_desc': 'Rocktastic support: report a bug, suggest a feature or a question, get in touch.',
        'contact_h': 'Report a bug or share an idea',
        'contact_intro': 'Something not working in Rocktastic, a question with a mistake, or an idea for a feature? '
                         'Tell me what happened – ideally with your browser or phone model and the mission number.',
        'contact_btn': 'Contact',
        'link_privacy': 'Privacy policy',
        'about_h': 'About the game',
        'about': [
            'Rocktastic is a daily geography game in the spirit of Wordle, with a twist: every question '
            '(“Click a country the Danube flows through”) has 5–15 correct answers, and you’re rewarded for '
            'picking the one nobody else thinks of. Your rocket’s fuel depends on how rare your correct answer '
            'was. There are five tiers, from Common to ROCKTASTIC, calculated live from all players’ answers. '
            'Collect enough fuel over 6 questions to land on Earth; the landing grade depends on your total.',
            'Players point at countries on a 3D globe without any labels. Paid “telescopes” help when stuck: '
            'terrain, country names, or an “Earth eclipse” that darkens the globe except a circle containing '
            'a correct answer. A second edition, Europe, uses a flat 2D map and adds capital-city questions. '
            'The Astronaut’s Log is a notebook-style diary with an opening 3D cover. It keeps the last 5 days '
            '(all replayable), tier breakdowns of every answer, and bronze/silver/gold badges. Live duels let '
            'friends play 5 rounds in real time with an invite code and a GeoGuessr-style clock that speeds up '
            'once someone answers.',
            'New questions are written every night at 23:59 by a scheduled Claude cloud agent. It takes random '
            'trivia clues from the TriviaQA dataset, turns each clue’s theme into a new country-set question in '
            'English and Polish, and orders the answers from obvious to obscure. A validation script then '
            'checks every question before it’s published.',
            'Rocktastic is also on iPhone, on the App Store, and on itch.io. The iOS version is just as polished '
            'as the web version: the same daily missions, World and Europe editions, telescopes, Astronaut’s Log '
            'and live duels – and duel invites work there too.',
        ],
        'features': [
            ('rocket', 'Daily mission', '6 questions with many correct countries each. Rarity-based scoring in 5 tiers, live from all players.'),
            ('globe', 'Globe and map', '3D globe for the World edition and a flat 2D map for Europe, with capital-city questions.'),
            ('scope', 'Telescopes', 'Hints: terrain, country names, or an Earth-eclipse circle computed server-side without revealing the answer.'),
            ('book', 'Astronaut’s Log', '3D opening cover, 5 days back (replayable), tier breakdowns and badges.'),
            ('users', 'Live duels', 'Invite code, temporary nicknames and a GeoGuessr-style timer – with no game server.'),
            ('lang', 'Two languages', 'English and Polish, with a language switch and localized map labels.'),
            ('sound', 'Synthesized sound', 'Soft sound design built with the Web Audio API, no audio files.'),
            ('spark', 'AI question pipeline', 'Scheduled Claude agent + TriviaQA seeds + automatic validation.'),
            ('apple', 'On iPhone', 'An App Store app as good as the web version, with working duel invites.'),
        ],
        'how_h': 'How it works',
        'how': [
            'Rarity is computed in PostgreSQL: each country’s share of all players’ picks, blended with an '
            'estimated starting share until real data arrives. Every question is guaranteed at least one '
            'ROCKTASTIC (+5) answer.',
            'The “Earth eclipse” hint is computed in the database: a deterministic, offset circle around a '
            'random non-obvious correct country. Only the centre and radius are sent to the browser.',
            'The duel has no game server. The room creator’s browser runs the rounds over a Realtime channel, '
            'and answers are scored by a read-only database function that saves nothing.',
        ],
        'stack_h': 'Built with',
        'stack': [
            ('Frontend', 'Next.js 16 (App Router, <code>/en</code> and <code>/pl</code> routes), React 19, TypeScript, Tailwind CSS 4'),
            ('Maps', 'MapLibre GL (globe and Mercator projections) with Natural Earth data, preprocessed with mapshaper'),
            ('Backend', 'Supabase (PostgreSQL). All game logic is in database functions, and tables are locked with '
                        'Row Level Security, so the browser never sees correct answers before answering.'),
            ('Multiplayer', 'Supabase Realtime (broadcast + presence channels)'),
            ('Content', 'Scheduled Claude cloud agent, TriviaQA dataset (Hugging Face), Node.js validation and publishing script'),
            ('Audio', 'Web Audio API (all sounds generated in code)'),
            ('Hosting', 'Vercel + Supabase, entirely on free tiers'),
        ],
        'all_tags': ['Next.js', 'React', 'TypeScript', 'Tailwind CSS', 'Supabase', 'PostgreSQL', 'Realtime',
                     'MapLibre GL', 'Web Audio API', 'i18n', 'AI content pipeline', 'game design'],
        'links_h': 'Project links',
        'link_play': 'Play Rocktastic',
        'link_contact': 'Report a bug or idea',
        'facts_h': 'Details',
        'facts': [('Status', 'live'), ('Platform', 'web browser, iPhone, itch.io'), ('Editions', 'World, Europe'),
                  ('Languages', 'English, Polish'), ('Price', 'free'), ('Original name', 'Odlot')],
        'ask': 'Ask a question',
        'showcase_label': 'Rocktastic: an example question and answer rarity tiers',
        'tagline': 'From the Moon to Earth in 6 questions. The rarer your correct answer, the more fuel.',
        'q_no': 'Question 2 / 6',
        'question': 'Click a country the Danube flows through',
        'answers': [('Germany', 'Common'), ('Austria', 'Uncommon'), ('Serbia', 'Rare'),
                    ('Croatia', 'Impressive'), ('Bulgaria', 'ROCKTASTIC')],
        'fuel': 'fuel',
    },
}

ROCKTASTIC_SHORT_EN = ('A daily geography game: fly a rocket from the Moon back to Earth by answering 6 questions '
                       'on a globe with no names. Every question has many correct countries, and the rarer your '
                       'correct pick, the more fuel you earn.')

# Teksty wspólnego szkieletu strony (nagłówek, stopka) – EN tylko na podstronie Rocktastic
UI = {
    'pl': {'skip': 'Przejdź do treści', 'nav': 'Główna nawigacja', 'projects': 'Projekty',
           'privacy': 'Polityka prywatności', 'contact': 'Kontakt', 'theme': 'Przełącz jasny / ciemny motyw',
           'cta': 'Napisz wiadomość', 'footer': 'Stopka', 'all': 'Wszystkie projekty', 'crumbs': 'Okruszki',
           'sections': 'Sekcje projektu'},
    'en': {'skip': 'Skip to content', 'nav': 'Main navigation', 'projects': 'Projects',
           'privacy': 'Privacy policy', 'contact': 'Contact', 'theme': 'Toggle light / dark theme',
           'cta': 'Send a message', 'footer': 'Footer', 'all': 'All projects', 'crumbs': 'Breadcrumbs',
           'sections': 'Project sections'},
}

# ---------------------------------------------------------------- markdown → HTML
EMAIL_RE = re.compile(r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b')


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', out)
    links = []

    def keep(m):
        links.append(f'<a href="{m.group(2)}">{m.group(1)}</a>')
        return f'\x00{len(links) - 1}\x00'

    out = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', keep, out)
    out = re.sub(r'https?://[^\s<,]+[^\s<,.)]', lambda m: f'<a href="{m.group(0)}">{m.group(0)}</a>', out)
    out = EMAIL_RE.sub(lambda m: f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>', out)
    return re.sub('\x00(\\d+)\x00', lambda m: links[int(m.group(1))], out)


def markdown(md):
    """Prosty konwerter: #, ##, listy '- ', akapity, **pogrubienie**, [link](url)."""
    out, items = [], []

    def flush():
        if items:
            out.append('<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>')
            items.clear()

    for raw in md.splitlines():
        line = raw.strip()
        if line.startswith('- '):
            items.append(inline(line[2:]))
            continue
        flush()
        if not line:
            continue
        if line.startswith('# '):
            out.append(f'<h1>{inline(line[2:])}</h1>')
        elif line.startswith('## '):
            out.append(f'<h2>{inline(line[3:])}</h2>')
        elif line.startswith(('Obowiązuje od:', 'Ostatnia aktualizacja:', 'Last updated:')):
            out.append(f'<p class="date">{inline(line)}</p>')
        else:
            out.append(f'<p>{inline(line)}</p>')
    flush()
    return '\n'.join(out)


# ---------------------------------------------------------------- szkielet
def page(path, title, description, body, depth, nav='', absolute=False, lang='pl', alternates=(), head_extra=''):
    p = '/' if absolute else '../' * depth
    u = UI[lang]
    canonical = SITE_URL + '/' + path.replace('index.html', '')
    alt = ''.join(f'<link rel="alternate" hreflang="{code}" href="{SITE_URL}/{href}">\n' for code, href in alternates)
    nav_items = [(u['projects'], 'index.html#projekty', 'projects'),
                 (u['privacy'], 'polityka-prywatnosci/', 'privacy'),
                 (u['contact'], 'index.html#kontakt', 'contact')]
    links = ''.join(
        f'<a href="{p}{href}"{" aria-current=page" if key == nav else ""}>{label}</a>'
        for label, href, key in nav_items)
    doc = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
{alt}<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Marcel Białas · marcelbialas.dev">
<meta property="og:locale" content="{"en_US" if lang == "en" else "pl_PL"}">
{f'<meta name="google-site-verification" content="{GOOGLE_VERIFICATION}">' + chr(10) if GOOGLE_VERIFICATION else ""}{head_extra}<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#f6f6fa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1117" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{p}favicon.ico" sizes="48x48">
<link rel="icon" href="{p}assets/favicon-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
<script>try{{var t=localStorage.getItem('theme')}}catch(e){{}}document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')</script>
<link rel="preload" href="{p}assets/fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/style.css">
</head>
<body>
<a class="skip" href="#tresc">{u['skip']}</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{p}index.html"><b>MB</b>marcelbialas.dev</a>
    <nav class="nav" aria-label="{u['nav']}">{links}</nav>
    <button class="theme" type="button" data-theme-toggle aria-label="{u['theme']}">{icon('sun', 'i sun')}{icon('moon', 'i moon')}</button>
    <a class="btn btn-primary" href="{p}index.html#kontakt">{u['cta']}</a>
  </div>
</header>
<main id="tresc">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© <span data-year>{date.today().year}</span> Marcel Białas</span>
    <nav aria-label="{u['footer']}">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="{GITHUB}">GitHub</a>
      <a href="{p}polityka-prywatnosci/">{u['privacy']}</a>
    </nav>
  </div>
</footer>
<script src="{p}assets/site.js" defer></script>
</body>
</html>
'''
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding='utf-8')
    print('✓', path)


FORM_TEXT = {
    'pl': {'heading': 'Zapytania i kontakt',
           'intro': 'Masz pytanie dotyczące aplikacji, chcesz zgłosić błąd lub porozmawiać '
                    'o współpracy? Napisz przez formularz albo bezpośrednio na mój e-mail.',
           'topic': 'Temat', 'topics': ['Zgłoszenie błędu', 'Pomysł na funkcję', 'Pytanie', 'Inne'],
           'reply': 'Zwykle odpowiadam w ciągu kilku dni', 'nospam': 'Bez newslettera i bez przekazywania danych dalej',
           'name': 'Imię', 'name_ph': 'np. Anna', 'email': 'Twój adres e-mail', 'email_ph': 'twoj@adres.pl',
           'message': 'Wiadomość', 'message_ph': 'Napisz, w czym mogę pomóc…', 'hp': 'Nie wypełniaj',
           'note': 'Dane wykorzystam wyłącznie do odpowiedzi.', 'privacy': 'Polityka prywatności',
           'send': 'Wyślij wiadomość'},
    'en': {'heading': 'Questions and contact',
           'intro': 'Have a question, want to report a bug or talk about working together? '
                    'Use the form or email me directly.',
           'topic': 'Topic', 'topics': ['Bug report', 'Feature idea', 'Question', 'Other'],
           'reply': 'I usually reply within a few days', 'nospam': 'No newsletter, and your data is never passed on',
           'name': 'Name', 'name_ph': 'e.g. Anna', 'email': 'Your email address', 'email_ph': 'you@example.com',
           'message': 'Message', 'message_ph': 'Tell me how I can help…', 'hp': 'Do not fill in',
           'note': 'I will use your details only to reply.', 'privacy': 'Privacy policy',
           'send': 'Send message'},
}


def contact_form(project=None, heading=None, intro=None, depth=0, lang='pl'):
    p = '../' * depth
    f = FORM_TEXT[lang]
    heading = heading or f['heading']
    intro = intro or f['intro']
    if project:
        topics = ''.join(f'<option>{t}</option>' for t in f['topics'])
        choice = (f'<input type="hidden" name="project" value="{project}">'
                  f'<div class="field full"><label for="topic">{f["topic"]}</label>'
                  f'<select id="topic" name="topic">{topics}</select></div>')
    else:
        options = ''.join(f'<option>{x["name"]}</option>' for x in PROJECTS)
        choice = ('<div class="field full"><label for="project">Dotyczy</label>'
                  f'<select id="project" name="project"><option value="">Ogólne / współpraca</option>{options}</select></div>')
    return f'''<section class="contact" id="kontakt" aria-labelledby="kontakt-h">
  <div>
    <h2 id="kontakt-h">{heading}</h2>
    <p>{intro}</p>
    <ul class="facts">
      <li>{icon('mail')}<a class="mono" href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li>{icon('clock')}{f['reply']}</li>
      <li>{icon('shield')}{f['nospam']}</li>
    </ul>
  </div>
  <form id="contact-form" novalidate>
    <div class="field"><label for="name">{f['name']}</label><input id="name" name="name" autocomplete="name" maxlength="80" placeholder="{f['name_ph']}" required></div>
    <div class="field"><label for="email">{f['email']}</label><input id="email" name="email" type="email" autocomplete="email" maxlength="120" placeholder="{f['email_ph']}" required></div>
    {choice}
    <div class="field full"><label for="message">{f['message']}</label><textarea id="message" name="message" maxlength="4000" placeholder="{f['message_ph']}" required></textarea></div>
    <label class="hp" aria-hidden="true">{f['hp']}<input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label>
    <div class="h-captcha" data-captcha="true"></div>
    <p class="status" role="status" hidden></p>
    <div class="form-foot">
      <small>{f['note']} <a href="{p}polityka-prywatnosci/">{f['privacy']}</a></small>
      <button class="btn btn-primary" type="submit">{f['send']}</button>
    </div>
  </form>
</section>'''


# ---------------------------------------------------------------- strony
def project_card(x):
    label, kind = x['status']
    tags = ''.join(f'<li>{t}</li>' for t in x['tags'])
    second = (f'<a class="link quiet" href="{x["url"]}">Zagraj {icon("ext")}</a>' if x.get('url') else
              f'<a class="link quiet" href="{x["slug"]}/polityka-prywatnosci/">Polityka prywatności</a>')
    store = (f'<a class="link quiet" href="{x["app_store"]}">App Store {icon("ext")}</a>'
             if x.get('app_store') else '')
    return f'''<article class="card">
  <div>
    <div class="card-top">
      <img src="{x['icon']}" alt="" width="56" height="56">
      <div><h3>{x['name']}</h3><div class="mono muted">{x['platform']}</div></div>
      <span class="pill {kind}">{label}</span>
    </div>
    <p style="margin-top:14px">{x['short']}</p>
  </div>
  <ul class="tags">{tags}</ul>
  <div class="card-foot">
    <a class="link" href="{x['slug']}/">Podstrona projektu {icon('arrow')}</a>
    {second}{store}
  </div>
</article>'''


def build_index():
    cards = '\n'.join(project_card(x) for x in PROJECTS)
    if len(PROJECTS) % 2:  # wolne miejsce w siatce → zapowiedź kolejnego projektu
        cards += f'''
<article class="card soon">
  <span class="pill">W przygotowaniu</span>
  <h3>Kolejny projekt</h3>
  <p>Tu pojawią się następne aplikacje. Masz pomysł, czego brakuje? <a class="link" href="#kontakt">Napisz {icon('arrow')}</a></p>
</article>'''
    body = f'''<div class="wrap">
  <section id="projekty" aria-labelledby="projekty-h">
    <div class="head">
      <div>
        <p class="eyebrow mono">Marcel Białas · marcelbialas.dev</p>
        <h1 id="projekty-h">Opublikowane projekty</h1>
        <p class="lead">Aplikacje, które tworzę po godzinach. Każdy projekt ma własną podstronę z opisem, polityką prywatności i formularzem kontaktowym.</p>
      </div>
    </div>
    <div class="projects">
{cards}
    </div>
  </section>
  {contact_form()}
</div>'''
    person = {'@type': 'Person', '@id': f'{SITE_URL}/#marcel', 'name': 'Marcel Białas',
              'alternateName': ['Marcel Bialas', 'marcelbialas.dev'], 'url': f'{SITE_URL}/',
              'email': f'mailto:{EMAIL}', 'sameAs': SAME_AS}
    site = {'@type': 'WebSite', '@id': f'{SITE_URL}/#site', 'name': 'Marcel Białas',
            'alternateName': ['Marcel Bialas', 'marcelbialas.dev', 'Marcel Białas dev'], 'url': f'{SITE_URL}/',
            'inLanguage': 'pl', 'publisher': {'@id': f'{SITE_URL}/#marcel'}}
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [person, site]}, ensure_ascii=False)
    names = ', '.join(x['name'] for x in PROJECTS)
    page('index.html', 'Marcel Białas – projekty i aplikacje (marcelbialas.dev)',
         f'Marcel Białas (marcelbialas.dev) – moje aplikacje i projekty: {names}. Opisy, polityki prywatności i kontakt.',
         body, 0, 'projects', head_extra=f'<script type="application/ld+json">{ld}</script>\n')


def project_shell(x, tab, inner, depth):
    p = '../' * depth
    base = '' if depth == 1 else '../'
    tabs = [('Opis projektu', f'{base}', 'about'),
            ('Polityka prywatności', f'{base}polityka-prywatnosci/', 'privacy'),
            ('Zgłoś błąd / kontakt', f'{base}kontakt/', 'contact')]
    tab_html = ''.join(f'<a href="{href or "./"}"{" aria-current=page" if key == tab else ""}>{label}</a>'
                       for label, href, key in tabs)
    label, kind = x['status']
    store = (f'<a class="btn btn-primary" href="{x["app_store"]}">{icon("apple")}Pobierz z App Store</a>'
             if x['app_store'] else
             f'<span class="btn btn-primary" aria-disabled="true">{icon("apple")}Wkrótce w App Store</span>')
    facts = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in x['facts'])
    store_link = (f'<li><a href="{x["app_store"]}">{icon("apple")}<span>App Store</span>{icon("ext", "i ext")}</a></li>'
                  if x['app_store'] else '')
    return f'''<div class="wrap">
  <nav class="crumbs" aria-label="Okruszki"><a href="{p}index.html#projekty">{icon('back')}Wszystkie projekty</a><span>/</span><span>{x['name']}</span></nav>
  <header class="hero">
    <div>
      <div class="meta"><span class="pill mono">{x['platform']}</span><span class="pill {kind}">{label}</span><span class="mono muted">Aktualizacja: {x['updated']}</span></div>
      <h1>{x['name']}</h1>
      <p class="lead">{x['lead']}</p>
    </div>
    <div class="actions">{store}<a class="btn btn-ghost" href="{base}kontakt/">{icon('mail')}Kontakt</a></div>
  </header>
  <div class="layout">
    <div>
      <nav class="tabs" aria-label="Sekcje projektu">{tab_html}</nav>
      {inner}
    </div>
    <aside class="aside">
      <section class="box">
        <h2>Linki do projektu</h2>
        <ul class="links">
          {store_link}
          <li><a href="{base}polityka-prywatnosci/">{icon('shield')}<span>Polityka prywatności</span></a></li>
          <li><a href="{base}kontakt/">{icon('mail')}<span>Zgłoś błąd lub pomysł</span></a></li>
        </ul>
      </section>
      <section class="box">
        <h2>Informacje</h2>
        <dl>{facts}</dl>
        <a class="btn btn-ghost btn-block" href="{base}polityka-prywatnosci/">{icon('shield')}Polityka prywatności</a>
        <a class="btn btn-primary btn-block" href="{base}kontakt/">{icon('mail')}Zadaj pytanie e-mailem</a>
      </section>
    </aside>
  </div>
</div>'''


def kilo_showcase(x, p):
    return f'''<figure class="showcase" style="margin:0" aria-label="KILO na ekranie blokady: przerwa między seriami">
  <div class="brandmark">
    <img src="{p}{x['icon']}" alt="Ikona KILO" width="92" height="92">
    <strong>KILO</strong>
    <span>Plan, progresja i przerwy – wszystko pod kontrolą, nawet bez odblokowania telefonu.</span>
  </div>
  <div class="lock" aria-hidden="true">
    <div class="row"><b>Wyciskanie sztangi leżąc</b><span>3 / 4</span></div>
    <div class="row"><span>Przerwa</span><span>Następnie: 80 kg × 8</span></div>
    <div class="timer">1:24</div>
    <div class="bar"><i></i></div>
    <div class="btns"><span>+15 s</span><span>Pomiń</span><span>Zalicz serię</span></div>
  </div>
</figure>'''


def build_project(x):
    slug = x['slug']
    feats = ''.join(f'<div class="feature"><h3>{icon(i)}{t}</h3><p>{d}</p></div>' for i, t, d in x['features'])
    about = ''.join(f'<p>{t}</p>' for t in x['about'])
    inner = f'''{kilo_showcase(x, '../') if slug == 'kilo' else ''}
      <div class="prose" style="margin-top:28px"><h2>Założenia i możliwości</h2>{about}</div>
      <div class="features">{feats}</div>'''
    page(f'{slug}/index.html', f'{x["name"]} – Marcel Białas', x['short'],
         project_shell(x, 'about', inner, 1), 1)

    # polityka prywatności projektu
    src = ROOT / 'content' / f'{slug}-polityka-prywatnosci.md'
    if slug == 'kilo' and APP_POLICY.exists():
        shutil.copyfile(APP_POLICY, src)
        print('  ↳ polityka skopiowana z aplikacji')
    policy = markdown(src.read_text(encoding='utf-8'))
    page(f'{slug}/polityka-prywatnosci/index.html', f'Polityka prywatności – {x["name"]}',
         f'Polityka prywatności aplikacji {x["name"]}.',
         project_shell(x, 'privacy', f'<article class="prose doc">{policy}</article>', 2), 2)

    # kontakt projektu
    form = contact_form(x['name'], 'Zgłoś błąd lub pomysł',
                        f'Coś nie działa w {x["name"]} albo brakuje Ci funkcji? Opisz, co się stało – '
                        'najlepiej z modelem telefonu i wersją aplikacji. Możesz też napisać prosto z aplikacji: '
                        'Ustawienia → Pomoc i opinie.', 2)
    page(f'{slug}/kontakt/index.html', f'Kontakt i wsparcie – {x["name"]}',
         f'Wsparcie aplikacji {x["name"]}: zgłoś błąd, zaproponuj funkcję, zadaj pytanie.',
         project_shell(x, 'contact', form.replace('class="contact"', 'class="contact" style="margin-top:0"'), 2), 2)


def rocktastic_showcase(t, p):
    rows = ''.join(
        f'<li style="--t:{hexc}"><span>{country}</span><b>{tier}</b><span class="mono">+{fuel}</span></li>'
        for (country, tier), (hexc, fuel) in zip(t['answers'], RT_TIERS))
    return f'''<figure class="showcase rt" style="margin:0" aria-label="{t['showcase_label']}">
  <div class="brandmark">
    <img class="wordmark" src="{p}assets/rocktastic-logo.png" alt="Rocktastic" width="820" height="145">
    <span>{t['tagline']}</span>
  </div>
  <div class="quiz" aria-hidden="true">
    <div class="q-no mono">{t['q_no']}</div>
    <div class="q">{t['question']}</div>
    <ul>{rows}</ul>
    <div class="q-foot mono">+1 … +5 {t['fuel']}</div>
  </div>
</figure>'''


def rocktastic_shell(x, lang, tab, inner):
    """Wspólny szkielet podstron Rocktastic (opis, polityka, kontakt) w danym języku."""
    t, u = ROCKTASTIC[lang], UI[lang]
    depth = t['pages'][tab].count('/')
    p = '../' * depth
    other = 'en' if lang == 'pl' else 'pl'
    switch = ''.join(
        f'<a href="{"./" if code == lang else p + ROCKTASTIC[other]["pages"][tab]}" lang="{code}" hreflang="{code}"'
        f'{" aria-current=true" if code == lang else ""}>{code.upper()}</a>' for code in ('pl', 'en'))
    link = {key: p + path for key, path in t['pages'].items()}
    tabs = ''.join(f'<a href="{link[key]}"{" aria-current=page" if key == tab else ""}>{label}</a>'
                   for label, key in t['tabs'])
    facts = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in t['facts'])
    ext = icon('ext', 'i ext')
    return f'''<div class="wrap">
  <nav class="crumbs" aria-label="{u['crumbs']}"><a href="{p}index.html#projekty">{icon('back')}{u['all']}</a><span>/</span><span>{x['name']}</span>
    <span class="lang" role="group" aria-label="Język / Language">{switch}</span></nav>
  <header class="hero">
    <div>
      <div class="meta"><span class="pill mono">{t['platform']}</span><span class="pill ok">{t['status']}</span><span class="pill ok">{t['store_pill']}</span><span class="mono muted">{t['daily']}</span></div>
      <h1>{x['name']}</h1>
      <p class="lead">{x['short'] if lang == 'pl' else ROCKTASTIC_SHORT_EN}</p>
    </div>
    <div class="actions"><a class="btn btn-primary" href="{x['url']}">{icon('rocket')}{t['play']}</a><a class="btn btn-ghost" href="{x['app_store']}">{icon('apple')}{t['app_store']}</a><a class="btn btn-ghost" href="{link['contact']}">{icon('mail')}{t['contact_btn']}</a></div>
  </header>
  <div class="layout">
    <div>
      <nav class="tabs" aria-label="{u['sections']}">{tabs}</nav>
      {inner}
    </div>
    <aside class="aside">
      <section class="box">
        <h2>{t['links_h']}</h2>
        <ul class="links">
          <li><a href="{x['url']}">{icon('rocket')}<span>{t['link_play']}</span>{ext}</a></li>
          <li><a href="{x['app_store']}">{icon('apple')}<span>{t['app_store']}</span>{ext}</a></li>
          <li><a href="{x['itch']}">{icon('gamepad')}<span>{t['link_itch']}</span>{ext}</a></li>
          <li><a href="{link['privacy']}">{icon('shield')}<span>{t['link_privacy']}</span></a></li>
          <li><a href="{link['contact']}">{icon('mail')}<span>{t['link_contact']}</span></a></li>
        </ul>
      </section>
      <section class="box">
        <h2>{t['facts_h']}</h2>
        <dl>{facts}</dl>
        <a class="btn btn-primary btn-block" href="{x['url']}">{icon('rocket')}{t['play']}</a>
        <a class="btn btn-ghost btn-block" href="{link['privacy']}">{icon('shield')}{t['link_privacy']}</a>
        <a class="btn btn-ghost btn-block" href="{link['contact']}">{icon('mail')}{t['ask']}</a>
      </section>
    </aside>
  </div>
</div>'''


def build_rocktastic(x):
    """Podstrony Rocktastic po polsku (/rocktastic/…) i angielsku (/rocktastic/en/…): opis, polityka, kontakt."""
    for lang, t in ROCKTASTIC.items():
        alternates = lambda key: [('pl', ROCKTASTIC['pl']['pages'][key]), ('en', ROCKTASTIC['en']['pages'][key]),
                                  ('x-default', ROCKTASTIC['pl']['pages'][key])]
        depth = lambda key: t['pages'][key].count('/')
        a = t['anchors']

        # opis
        about = ''.join(f'<p>{para}</p>' for para in t['about'])
        feats = ''.join(f'<div class="feature"><h3>{icon(i)}{h}</h3><p>{d}</p></div>' for i, h, d in t['features'])
        how = ''.join(f'<li>{item}</li>' for item in t['how'])
        stack = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in t['stack'])
        tags = ''.join(f'<li>{tag}</li>' for tag in t['all_tags'])
        inner = f'''<div id="{a[0]}" class="anchor">{rocktastic_showcase(t, '../' * depth('about'))}</div>
      <div class="prose" style="margin-top:28px"><h2>{t['about_h']}</h2>{about}</div>
      <div class="features">{feats}</div>
      <div class="prose anchor" id="{a[1]}" style="margin-top:36px"><h2>{t['how_h']}</h2><ul>{how}</ul></div>
      <section class="anchor" id="{a[2]}" style="margin-top:36px">
        <div class="prose"><h2>{t['stack_h']}</h2></div>
        <dl class="stack">{stack}</dl>
        <ul class="tags" style="margin-top:16px">{tags}</ul>
      </section>'''
        desc = x['short'] if lang == 'pl' else ROCKTASTIC_SHORT_EN
        page(t['pages']['about'] + 'index.html', t['title'], desc, rocktastic_shell(x, lang, 'about', inner),
             depth('about'), lang=lang, alternates=alternates('about'))

        # polityka prywatności
        policy = markdown((ROOT / 'content' / t['policy_file']).read_text(encoding='utf-8'))
        page(t['pages']['privacy'] + 'index.html', t['policy_title'], t['policy_desc'],
             rocktastic_shell(x, lang, 'privacy', f'<article class="prose doc">{policy}</article>'),
             depth('privacy'), lang=lang, alternates=alternates('privacy'))

        # kontakt / zgłoszenie błędu
        form = contact_form(x['name'], t['contact_h'], t['contact_intro'], depth('contact'), lang)
        page(t['pages']['contact'] + 'index.html', t['contact_title'], t['contact_desc'],
             rocktastic_shell(x, lang, 'contact', form.replace('class="contact"', 'class="contact" style="margin-top:0"')),
             depth('contact'), lang=lang, alternates=alternates('contact'))


def build_privacy():
    md = (ROOT / 'content' / 'polityka-prywatnosci.md').read_text(encoding='utf-8')
    body = f'<div class="wrap"><article class="prose doc" style="padding-top:36px">{markdown(md)}</article></div>'
    page('polityka-prywatnosci/index.html', 'Polityka prywatności – marcelbialas.dev',
         'Polityka prywatności strony marcelbialas.dev.', body, 1, 'privacy')


def build_404():
    body = f'''<div class="wrap"><section class="head" style="border:0;display:block">
  <h1>Nie ma takiej strony</h1>
  <p class="lead">Link mógł się zmienić. Wróć do listy projektów albo napisz do mnie.</p>
  <p style="margin-top:20px;display:flex;gap:10px;flex-wrap:wrap"><a class="btn btn-primary" href="/">Wszystkie projekty</a><a class="btn btn-ghost" href="mailto:{EMAIL}">{icon('mail')}{EMAIL}</a></p>
</section></div>'''
    page('404.html', 'Nie znaleziono – marcelbialas.dev', 'Strona nie istnieje.', body, 0, absolute=True)


def build_meta():
    urls = ['', 'polityka-prywatnosci/'] + [
        f'{x["slug"]}/{s}' for x in PROJECTS
        for s in x.get('pages', ('', 'polityka-prywatnosci/', 'kontakt/'))]
    today = date.today().isoformat()
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{SITE_URL}/{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)
        + '</urlset>\n', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n', encoding='utf-8')
    (ROOT / '.nojekyll').write_text('', encoding='utf-8')
    print('✓ sitemap.xml, robots.txt')


if __name__ == '__main__':
    build_index()
    for project in PROJECTS:
        if project['slug'] == 'rocktastic':
            build_rocktastic(project)
        else:
            build_project(project)
    build_privacy()
    build_404()
    build_meta()
