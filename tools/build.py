#!/usr/bin/env python3
"""Buduje wszystkie strony HTML marcelbialas.dev.

Uruchom z folderu strony:   python3 tools/build.py

- Nowy projekt: dopisz go do PROJECTS (i ewentualnie jego politykę w content/).
- Polityka KILO jest kopiowana z aplikacji (assets/legal/polityka_prywatnosci.md),
  jeśli folder aplikacji leży obok – dzięki temu strona i aplikacja mają ten sam tekst.
"""
import html
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = 'https://bialasssek.github.io'   # zmień po kupnie domeny, np. https://marcelbialas.dev
EMAIL = 'marcelbialas.dev@gmail.com'
GITHUB = 'https://github.com/bialasssek'
APP_POLICY = ROOT.parent / 'flutter_aplication_1' / 'assets' / 'legal' / 'polityka_prywatnosci.md'

# ---------------------------------------------------------------- ikony
ICONS = {
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'back': '<path d="M19 12H5M11 6l-6 6 6 6"/>',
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
        'status': ('Wkrótce w App Store', 'warn'),
        'updated': '1.12.2026',
        'short': 'Polski dziennik treningu siłowego z planem dopasowanym do Ciebie i automatyczną '
                 'progresją. Działa w 100% offline, bez konta i bez reklam.',
        'lead': 'Aplikacja do treningu siłowego po polsku: układa plan, podpowiada ciężar na każdą '
                'serię i pilnuje progresji – a wszystkie dane zostają na Twoim telefonie.',
        'tags': ['Flutter', 'SwiftUI', 'WidgetKit', 'Live Activities'],
        'app_store': '',   # link do App Store po publikacji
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
]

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
        elif line.startswith('Obowiązuje od:'):
            out.append(f'<p class="date">{inline(line)}</p>')
        else:
            out.append(f'<p>{inline(line)}</p>')
    flush()
    return '\n'.join(out)


# ---------------------------------------------------------------- szkielet
def page(path, title, description, body, depth, nav='', absolute=False):
    p = '/' if absolute else '../' * depth
    canonical = SITE_URL + '/' + path.replace('index.html', '')
    nav_items = [('Projekty', 'index.html#projekty', 'projects'),
                 ('Polityka prywatności', 'polityka-prywatnosci/', 'privacy'),
                 ('Kontakt', 'index.html#kontakt', 'contact')]
    links = ''.join(
        f'<a href="{p}{href}"{" aria-current=page" if key == nav else ""}>{label}</a>'
        for label, href, key in nav_items)
    doc = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#f6f6fa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1117" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<script>try{{var t=localStorage.getItem('theme')}}catch(e){{}}document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')</script>
<link rel="preload" href="{p}assets/fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/style.css">
</head>
<body>
<a class="skip" href="#tresc">Przejdź do treści</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{p}index.html"><b>MB</b>marcelbialas.dev</a>
    <nav class="nav" aria-label="Główna nawigacja">{links}</nav>
    <button class="theme" type="button" data-theme-toggle aria-label="Przełącz jasny / ciemny motyw">{icon('sun', 'i sun')}{icon('moon', 'i moon')}</button>
    <a class="btn btn-primary" href="{p}index.html#kontakt">Napisz wiadomość</a>
  </div>
</header>
<main id="tresc">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© <span data-year>{date.today().year}</span> Marcel Białas</span>
    <nav aria-label="Stopka">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="{GITHUB}">GitHub</a>
      <a href="{p}polityka-prywatnosci/">Polityka prywatności</a>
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


def contact_form(project=None, heading='Zapytania i kontakt', intro=None, depth=0):
    p = '../' * depth
    intro = intro or ('Masz pytanie dotyczące aplikacji, chcesz zgłosić błąd lub porozmawiać '
                      'o współpracy? Napisz przez formularz albo bezpośrednio na mój e-mail.')
    if project:
        choice = (f'<input type="hidden" name="project" value="{project}">'
                  '<div class="field full"><label for="topic">Temat</label>'
                  '<select id="topic" name="topic"><option>Zgłoszenie błędu</option>'
                  '<option>Pomysł na funkcję</option><option>Pytanie</option><option>Inne</option>'
                  '</select></div>')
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
      <li>{icon('clock')}Zwykle odpowiadam w ciągu kilku dni</li>
      <li>{icon('shield')}Bez newslettera i bez przekazywania danych dalej</li>
    </ul>
  </div>
  <form id="contact-form" novalidate>
    <div class="field"><label for="name">Imię</label><input id="name" name="name" autocomplete="name" maxlength="80" placeholder="np. Anna" required></div>
    <div class="field"><label for="email">Twój adres e-mail</label><input id="email" name="email" type="email" autocomplete="email" maxlength="120" placeholder="twoj@adres.pl" required></div>
    {choice}
    <div class="field full"><label for="message">Wiadomość</label><textarea id="message" name="message" maxlength="4000" placeholder="Napisz, w czym mogę pomóc…" required></textarea></div>
    <label class="hp" aria-hidden="true">Nie wypełniaj<input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label>
    <div class="h-captcha" data-captcha="true"></div>
    <p class="status" role="status" hidden></p>
    <div class="form-foot">
      <small>Dane wykorzystam wyłącznie do odpowiedzi. <a href="{p}polityka-prywatnosci/">Polityka prywatności</a></small>
      <button class="btn btn-primary" type="submit">Wyślij wiadomość</button>
    </div>
  </form>
</section>'''


# ---------------------------------------------------------------- strony
def project_card(x):
    label, kind = x['status']
    tags = ''.join(f'<li>{t}</li>' for t in x['tags'])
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
    <a class="link quiet" href="{x['slug']}/polityka-prywatnosci/">Polityka prywatności</a>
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
    page('index.html', 'Marcel Białas – projekty i aplikacje',
         'Aplikacje Marcela Białasa: opisy projektów, polityki prywatności i kontakt.', body, 0, 'projects')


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
    urls = ['', 'polityka-prywatnosci/'] + [f'{x["slug"]}/{s}' for x in PROJECTS
                                            for s in ('', 'polityka-prywatnosci/', 'kontakt/')]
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
        build_project(project)
    build_privacy()
    build_404()
    build_meta()
