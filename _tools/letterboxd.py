"""Keeps the films page in step with Letterboxd.

    python3 _tools/letterboxd.py feed            new entries from your public feed
                                                 (what the daily job runs)
    python3 _tools/letterboxd.py export FILE.zip bring in a whole Letterboxd export

It writes _data/films.json (the list), _films/<film>.html (one file per review),
assets/img/films/ (posters) and, from an export, _data/film_favourites.yml.
Each film appears once, with its latest diary entry. Films marked as watched but
never logged have no date ('watched' is empty). Only the Python that comes with
the computer is needed.
"""
import csv
import html
import io
import json
import pathlib
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIST = ROOT / '_data' / 'films.json'
FAVOURITES = ROOT / '_data' / 'film_favourites.yml'
REVIEWS = ROOT / '_films'
POSTERS = ROOT / 'assets' / 'img' / 'films'
NS = {'lb': 'https://letterboxd.com', 'tmdb': 'https://themoviedb.org'}
AGENT = {'User-Agent': 'films-page-update'}


# ---------- review text ----------------------------------------------------

class Cleaner(HTMLParser):
    """Keeps paragraphs, quotations, line breaks, italics, bold and links, and
    drops everything else. Two or more dashes in the text become a long dash."""
    INLINE = ('i', 'em', 'b', 'strong', 'a')

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.open = [], []

    def handle_starttag(self, tag, attrs):
        if tag == 'blockquote':
            self.out.append('<blockquote>')
        elif tag == 'p':
            self.out.append('<p>' + ''.join(start for _, start in self.open))
        elif tag == 'br':
            self.out.append('<br>')
        elif tag in self.INLINE:
            start = f'<{tag}>'
            if tag == 'a':
                href = dict(attrs).get('href') or ''
                if not href.startswith(('http://', 'https://')):
                    return
                start = f'<a href="{escape(href)}">'
            self.open.append((tag, start))
            self.out.append(start)

    def handle_endtag(self, tag):
        if tag == 'p':
            self.out.append(''.join(f'</{name}>' for name, _ in reversed(self.open)) + '</p>')
        elif tag == 'blockquote':
            self.out.append('</blockquote>')
        elif tag in [name for name, _ in self.open]:
            at = max(i for i, (name, _) in enumerate(self.open) if name == tag)
            inner = self.open[at + 1:]
            self.out.append(''.join(f'</{name}>' for name, _ in reversed(inner)) + f'</{tag}>'
                            + ''.join(start for _, start in inner))
            del self.open[at]

    def handle_data(self, data):
        self.out.append(escape(re.sub('[\u2012-\u2015-]{2,}', '\u2014', data)))


def escape(text):
    """Safe inside HTML and inside Jekyll, which would otherwise read { } as code."""
    return html.escape(text, quote=True).replace('{', '&#123;').replace('}', '&#125;')


def clean(markup):
    cleaner = Cleaner()
    cleaner.feed(markup)
    cleaner.close()
    text = ''.join(cleaner.out)
    text = re.sub(r'<p>(?:\s|<br>)*</p>', '', text)
    return text.strip()


def paragraphs(text):
    return ''.join('<p>' + part.strip().replace('\n', '<br>') + '</p>'
                   for part in re.split(r'\n\s*\n', text) if part.strip())


def from_export(review):
    """The export writes paragraphs as blank lines; turn them into HTML."""
    review = review.replace('\r\n', '\n').strip()
    parts = re.split(r'(?is)<blockquote>(.*?)</blockquote>', review)
    out = ''
    for i, part in enumerate(parts):
        out += f'<blockquote>{paragraphs(part)}</blockquote>' if i % 2 else paragraphs(part)
    return clean(out)


# ---------- the list and its files -----------------------------------------

def load():
    return json.loads(LIST.read_text(encoding='utf-8')) if LIST.exists() else []


def save(films):
    films.sort(key=lambda f: (f['watched'], f['logged']), reverse=True)
    LIST.parent.mkdir(exist_ok=True)
    LIST.write_text(json.dumps(films, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def key(title, year):
    return (unicodedata.normalize('NFC', title).casefold().strip(), str(year))


def find(films, title, year, tmdb=None):
    for film in films:
        if tmdb and film.get('tmdb') == tmdb:
            return film
    for film in films:
        if key(film['title'], film['year']) == key(title, year) and not (tmdb and film.get('tmdb')):
            return film
    return None


def new_slug(films, title, year):
    ascii_title = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    base = re.sub(r'[^a-z0-9]+', '-', ascii_title.lower()).strip('-') or 'film'
    slug, n = f'{base}-{year}', 2
    taken = {f['slug'] for f in films}
    while slug in taken:
        slug, n = f'{base}-{year}-{n}', n + 1
    return slug


def write_review(film, body):
    """One file per reviewed film; no file when the latest entry has no review."""
    path = REVIEWS / (film['slug'] + '.html')
    film['review'] = bool(body)
    if not body:
        path.unlink(missing_ok=True)
        return
    front = [f"title: {json.dumps(film['title'], ensure_ascii=False)}",
             f"released: {film['year']}",
             f"watched: \"{film['watched']}\""]
    if film.get('poster'):
        front.append(f"poster: {film['poster']}")
    front.append(f"letterboxd: {json.dumps(film['link'])}")
    REVIEWS.mkdir(exist_ok=True)
    path.write_text('---\n' + '\n'.join(front) + '\n---\n' + body + '\n', encoding='utf-8')


def read_review(film):
    path = REVIEWS / (film['slug'] + '.html')
    return path.read_text(encoding='utf-8').split('---\n', 2)[2].strip() if path.exists() else ''


def fetch(url, limit=3_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f'{url} is unexpectedly large')
    return data


def add_poster(film, url):
    path = POSTERS / (film['slug'] + '.jpg')
    if not path.exists():
        if not url.startswith('https://a.ltrbxd.com/'):
            return
        try:
            data = fetch(url)
        except Exception as problem:            # a missing poster must not stop the update
            print(f"::warning::no poster for {film['title']}: {problem}")
            return
        if data[:2] != b'\xff\xd8':             # not a JPEG
            return
        POSTERS.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    film['poster'] = f'/assets/img/films/{path.name}'


# ---------- the two sources -------------------------------------------------

def feed_url():
    social = (ROOT / '_data' / 'social.yml').read_text(encoding='utf-8')
    address = re.search(r'^letterboxd:\s*"?(https://letterboxd\.com/[A-Za-z0-9_]+)/?"?\s*$', social, re.M)
    if not address:
        sys.exit('::error::no Letterboxd address in _data/social.yml')
    return address.group(1) + '/rss/'


def from_feed():
    try:
        root = ET.fromstring(fetch(feed_url()))
    except Exception as problem:
        sys.exit(f'::error::could not read the Letterboxd feed: {problem}')
    entries = []
    for item in root.findall('./channel/item'):
        title = item.findtext('lb:filmTitle', namespaces=NS)
        watched = item.findtext('lb:watchedDate', namespaces=NS)
        if not title or not watched:
            continue                            # lists, and reviews with no date
        entries.append((watched, item))
    if not entries:
        sys.exit('::error::the Letterboxd feed has no films in it; nothing changed')

    films, added, changed = load(), [], 0
    for watched, item in reversed(entries):      # the feed is newest first
        title = item.findtext('lb:filmTitle', namespaces=NS)
        year = int(item.findtext('lb:filmYear', namespaces=NS) or 0)
        tmdb = item.findtext('tmdb:movieId', namespaces=NS)
        description = item.findtext('description') or ''
        image = re.search(r'<img src="([^"]+)"', description)

        film = find(films, title, year, tmdb)
        if film and watched < film['watched']:
            continue                            # an older viewing of a listed film
        before = dict(film) if film else None
        old_review = read_review(film) if film else ''
        if not film:
            film = {'title': title, 'year': year, 'slug': new_slug(films, title, year), 'logged': watched}
            films.append(film)
            added.append(title)
        elif watched > film['watched']:
            film['logged'] = watched
        film.update(watched=watched, link=item.findtext('link'))
        if tmdb:
            film['tmdb'] = tmdb
        if image:
            add_poster(film, image.group(1))

        body = clean(description)
        if re.fullmatch(r'<p>Watched on [^<]*\.</p>', body):
            body = ''
        write_review(film, body)
        if before and (before != film or old_review != body):
            changed += 1
    save(films)
    print(f'::notice::feed: {len(entries)} entries read, {len(added)} films added, {changed} updated'
          + (': ' + ', '.join(added) if added else ''))


def favourite_posters():
    """Poster addresses already chosen for favourites, so an import keeps them."""
    posters, title = {}, None
    for line in FAVOURITES.read_text(encoding='utf-8').splitlines() if FAVOURITES.exists() else []:
        if line.startswith('- title: '):
            title = json.loads(line[len('- title: '):])
        elif line.startswith('  poster: ') and title:
            posters[title] = line[len('  poster: '):].strip().strip('"')
    return posters


def from_zip(source):
    archive = zipfile.ZipFile(source)

    def rows(name):
        return list(csv.DictReader(io.StringIO(archive.read(name).decode('utf-8-sig'))))

    latest = {}
    for row in sorted(rows('diary.csv'), key=lambda r: (r['Watched Date'], r['Date'])):
        if row['Watched Date']:
            latest[key(row['Name'], row['Year'])] = row
    reviews = rows('reviews.csv')
    by_link = {r['Letterboxd URI']: r['Review'] for r in reviews}
    by_day = {(key(r['Name'], r['Year']), r['Watched Date']): r['Review'] for r in reviews}

    films = load()
    for name, row in latest.items():
        year = int(row['Year'] or 0)
        film = find(films, row['Name'], year)
        if film and film['watched'] > row['Watched Date']:
            continue                            # the list is already newer than the export
        if not film:
            film = {'title': row['Name'], 'year': year, 'slug': new_slug(films, row['Name'], year)}
            films.append(film)
        film.update(watched=row['Watched Date'], logged=row['Date'], link=row['Letterboxd URI'])
        poster = POSTERS / (film['slug'] + '.jpg')
        if poster.exists():
            film['poster'] = f'/assets/img/films/{poster.name}'
        review = by_link.get(row['Letterboxd URI']) or by_day.get((name, row['Watched Date']), '')
        write_review(film, from_export(review) if review else '')

    # marked as watched but never logged: listed with no date, under "Before Apr 2020"
    for row in rows('watched.csv'):
        year = int(row['Year'] or 0)
        if key(row['Name'], year) not in latest and not find(films, row['Name'], year):
            films.append({'title': row['Name'], 'year': year, 'slug': new_slug(films, row['Name'], year),
                          'watched': '', 'logged': row['Date'], 'link': row['Letterboxd URI'], 'review': False})
    save(films)

    # the four favourites (nothing else in the profile is used)
    watched = {r['Letterboxd URI']: r for r in rows('watched.csv')}
    chosen = [watched[link.strip()] for link in rows('profile.csv')[0]['Favorite Films'].split(',')
              if link.strip() in watched]
    if chosen:
        posters = favourite_posters()
        lines = ['# Your Letterboxd top four, shown at the top of the films page. The daily',
                 '# update cannot see them, so edit this by hand when they change. "poster" is',
                 '# the web address of a picture; without one the title is shown.']
        for row in chosen:
            lines += [f"- title: {json.dumps(row['Name'], ensure_ascii=False)}",
                      f"  year: {int(row['Year'] or 0)}",
                      f"  link: {json.dumps(row['Letterboxd URI'])}"]
            if row['Name'] in posters:
                lines.append(f"  poster: {json.dumps(posters[row['Name']])}")
        FAVOURITES.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'export: {len(films)} films, {sum(f["review"] for f in films)} with a review, {len(chosen)} favourites')


if __name__ == '__main__':
    if sys.argv[1:] == ['feed']:
        from_feed()
    elif len(sys.argv) == 3 and sys.argv[1] == 'export':
        from_zip(sys.argv[2])
    else:
        sys.exit(__doc__)
