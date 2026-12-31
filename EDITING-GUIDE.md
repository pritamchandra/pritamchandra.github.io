# Editing Guide: pritamchandra.github.io

How to update the site. You never need to edit a template: everything here is
either normal writing (Markdown) or short `key: value` lines (YAML). If
something looks like real code, stop and ask.

## 0. Publishing a change

This folder **is** the website. Edit files here, then send them to GitHub,
which rebuilds the live site in a minute or two.

1. Make your edits and save.
2. Optionally preview them first (see §8).
3. In Terminal, from this folder, one line at a time:

```bash
git add -A
```

```bash
git commit -m "Say what you changed"
```

```bash
git pull --rebase
```

(The films job adds to GitHub by itself, so fetch its additions first.)

```bash
git push
```

Then reload [pritamchandra.github.io](https://pritamchandra.github.io). If it
looks unchanged, hard-refresh (Cmd+Shift+R).

- `git status` shows what has changed, without changing anything.
- If `git push` asks you to log in, use your GitHub username and a
  [personal access token](https://github.com/settings/tokens) as the password.
- If a push is rejected because the remote has work you don't, run `git pull`,
  then push again.
- [GitHub Desktop](https://desktop.github.com) does the same three steps with
  buttons, if you prefer.

## 1. Where things live

```
index.md              the About text on the home page
_data/                publications, preprints, notes, service, links, verses
_includes/teaching-description.md   the Teaching Experience text
_posts/               one file per post
_books/               one file per poem or piece in a collection
_reading/             one file per book on the reading list
_films/               film reviews, written by the Letterboxd job (§7)
blog/<name>/index.md  one folder per collection
blog/tag/<name>/      one tiny file per tag
assets/               CV, papers, notes, images, audio, video
for_later/            your scratch space: never published
_layouts/, _includes/ the templates (no need to open them)
CLAUDE.md             how the site is built, for a future developer or AI
```

`for_later/` is excluded from the site, so drop drafts, PDFs or notes there
and ask for one to be turned into a post when you're ready.

**Leaving a field blank:** write `key:` with nothing after it, never
`key: ""`. The first means "no value"; the second can leave an empty gap on
the page.

## 2. The home page

It opens showing only your About text. The menu button (or the word "menu" in
your text) brings in the sidebar (Contents and Links) and the sections below.
On a phone, the menu shows one section at a time, or everything together
if you choose All.

**About text.** Edit the paragraphs below the second `---` in `index.md`.
Writing `[menu](#menu)` makes a word that opens the menu. `bhatia_link` in the
front matter is the link used for Rajendra Bhatia in the teaching text.

**CV.** Replace `assets/pritam-chandra-cv.pdf` with the new file, same name.

**Photo.** The "A Photo" link opens `assets/img/DP.jpg`. Replace that file, same
name, to change the picture.

**Links.** Edit `_data/social.yml`. A blank value hides that link.

**Publications and preprints:** `_data/publications.yml`,
`_data/preprints.yml`. Copy a block and change it. Keep the newest at the top:
numbering counts up from the bottom automatically.

```yaml
- year: 2027
  title: "Your New Paper"
  authors: "<strong>Pritam Chandra</strong>, Coauthor"
  venue: "Journal Name"
  link: "https://link-to-the-paper"
```

`authors` and `venue` accept Markdown links. Leave `venue:` or `link:` blank if
you don't have one. For a PDF of your own, put it in `assets/preprints/` and
use `link: "/assets/preprints/file.pdf"`.

**Lecture notes:** `_data/notes.yml`, in groups, each with its own `heading:`.
Each note has a `title`, a `semester` (such as "Fall 2026") and a `link`. Keep
each group newest first. `in_progress: true` adds a `*` and moves the note
below the finished ones; delete that line when you finish it.

**Handwritten notes:** the files in `assets/notes/hndw/` are smaller copies
(pages saved as images). Your full-size originals are in
`for_later/hndw-originals/`, which stays on your Mac and is never uploaded, so
back it up yourself. For a new or updated file, put it in `assets/notes/hndw/`
and ask for it to be shrunk before pushing. The chapter titles in each PDF's
sidebar come from `_tools/chapter_titles.json`; change a title there and ask for
it to be applied.

**Academic service:** `_data/service.yml`, with `year`, `title`, `link` and
`description`.

**Teaching experience:** plain text in
`_includes/teaching-description.md`.

## 3. A new post

Create `_posts/YYYY-MM-DD-some-title.md` (the date in the name is required):

```markdown
---
title: "My New Post"
description: "One sentence for search engines."
date: 2027-01-15
tags: [Faith, Prose]
preview: "One or two sentences shown in the blog's list."
---
Your text, as normal Markdown.
```

Optional lines for the front matter:

| Line | What it does |
|---|---|
| `subtitle: "..."` | a line under the title |
| `align: justify` | justified text (`center` also works; default is left) |
| `note: \|` followed by indented lines | an introductory note above the text |
| `thumbnail: /assets/img/x.png` | a small picture beside the post in the blog list |

Essays and stories here use `align: justify`; poems and lyrics don't. Verse
blocks are never justified, even on a justified page.

**Tags** must be spelled and capitalised the same everywhere (`CS` and `cs`
are different tags). A new tag needs a page: copy any folder in `blog/tag/`,
rename it to the lower-case tag, and change `tag:` and `title:` inside.

### Poems and lyrics

```html
<p class="verse">Line one of the poem,
line two of the poem,

a new stanza after a blank line.</p>
```

Indent a line with `&emsp;` at its start (once per level). Inside a block like
this, type curly quotes and dashes directly (`’ “ ” —`).

For a song with section names and chords:

```html
<div class="lyrics-wrap">
  <span class="lyrics-tag">Verse 1</span>
  <p class="chords">G &middot; D &middot; Em &middot; C</p>
  <p class="verse">The words...</p>
</div>
```

### Mathematics

Inline math is `$...$`. A displayed equation goes in a `<div>`, which stops
Markdown from damaging the LaTeX:

```html
<div>
\[ F(A,B) = \left(A^{1/2} B A^{1/2}\right)^{1/2} \]
</div>
```

It is centred if it fits, and scrolls sideways on its own if it doesn't.

In **inline** math, Markdown can silently mangle some characters. Use
`\ast` not `*`, `\lvert ... \rvert` not `|`, and keep `\#`, `\!`, `\{` and `\}`
inside a `<div>`.

Theorem and proof boxes (write each paragraph in `<p>`):

```html
<div class="thm">
  <span class="thm-label">Lemma 1</span>
  <div class="thm-body">
    <p>Statement, with $math$.</p>
  </div>
</div>

<div class="proof">
  <p><span class="proof-label">Proof.</span> The argument. $\blacksquare$</p>
</div>
```

Type the end-of-proof square yourself (`$\blacksquare$`).

Box text is italic, as theorem statements are. For an algorithm, open the box
with `<div class="thm algorithm">` so its text stays upright.

### Audio

Put the recording in `assets/audio/`, add these lines to the front matter:

```yaml
audio_src: "/assets/audio/song.m4a"
audio_duration: "3:42"
audio_instruments: "guitar, voice"
audio_caption: "Recorded at home."
```

and this line where the player should appear:

```liquid
{% include audio-player.html src=page.audio_src duration=page.audio_duration instruments=page.audio_instruments caption=page.audio_caption %}
```

The player appears only once the file is really there, so you can post the
words first. ("Sailor Take Me" is waiting for `assets/audio/sailor-take-me.m4a`.)
If a recording won't play, ask: it usually needs converting.

### Images and video

A full-width picture (add `gallery-inset` to make it a little narrower):

```html
<figure class="gallery-full">
  <img src="/assets/img/picture.jpg" alt="What it shows">
  <figcaption>Optional caption.</figcaption>
</figure>
```

Use `gallery-float-left` or `gallery-float-right` instead for a small picture
with text wrapping around it.

YouTube:

```html
<figure class="gallery-video">
  <div class="video-frame">
    <iframe src="https://www.youtube-nocookie.com/embed/VIDEO-ID" title="A title" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe>
  </div>
</figure>
```

Your own clip: convert iPhone `.MOV` files to H.264 `.mp4` first
(`avconvert --preset Preset1920x1080 --source clip.MOV --output clip.mp4`),
put it in `assets/video/`, then:

```html
<figure class="gallery-full">
  <video controls playsinline preload="metadata" poster="/assets/video/clip-poster.jpg">
    <source src="/assets/video/clip.mp4" type="video/mp4">
    <a href="/assets/video/clip.mp4">Download the video</a>.
  </video>
</figure>
```

### References and footnotes

```html
A known result <a class="ref-link" href="#ref-1">[1]</a>.

<section class="references">
  <h2>References</h2>
  <ol>
    <li id="ref-1">Author (Year). <em>Title</em>. Publisher.</li>
  </ol>
</section>
```

Footnotes are plain Markdown: `text[^1]`, then `[^1]: The note.` anywhere in
the file.

## 4. A new collection

**1.** Pick a short name, e.g. `watched-alone`. Create
`blog/watched-alone/index.md`:

```yaml
---
layout: book
title: "Watched, Mostly Alone"
description: "One sentence."
book_slug: watched-alone
book_title: "Watched, Mostly Alone"
subtitle: "notes on film"
tags: [Film]
date: 2027-01-15 12:00:00 +0530
note:
preview: "Shown in the blog's list."
---
```

The `date:` needs the time as shown. `subtitle:` and `note:` accept Markdown;
use `note: |` with indented lines for anything long. `align: justify` here
justifies every piece.

**2.** One file per piece in `_books/`:

```yaml
---
book: watched-alone
order: 1
title: "Some Film"
slug: some-film
date: 2027-01-10
subtitle:
epigraph:
  text: |
    *“A quoted line.”*
  cite: "— Source"
gloss:
---
The text of the piece.
```

- `slug` becomes the piece's own link (`.../watched-alone/#some-film`).
- `date`, `subtitle`, `epigraph` and `gloss` are optional.
- The epigraph appears exactly as typed: add your own quotation marks, italics
  and dash.
- For a translated song, put `*[Listen to Title](https://...)*` above the words.

**Order:** pieces with a `date` come first, newest first; pieces without one
follow, by `order`.

**Chapters (optional),** as in Homilies. Create
`_data/books/watched-alone-chapters.yml`:

```yaml
chapters:
  - number: "1"
    id: "first"
    title: "First Chapter"
    intro:
```

and add `chapter: "1"` and `chapter_order: 1` to each piece. Chapters appear in
the order listed (Homilies keeps the Bible's order). The printed numbers follow
the list, so you can insert a chapter anywhere; `number` is only a label that
pieces point to.

## 5. Bible verse popups

In the text:

```html
<a href="#" class="verse-ref" data-verse="Colossians 1:17">Colossians 1:17</a>
```

and add the verse to `_data/bible_verses.yml`, with exactly the same key:

```yaml
"Colossians 1:17": "He is before all things, and in him all things hold together."
```

Keep the attribution comment at the top of that file, and quote single verses
rather than long passages.

## 6. The reading list

One file per book in `_reading/`:

```yaml
---
title: "The Name of the Wind"
author: "Patrick Rothfuss"
cover: "https://covers.openlibrary.org/b/isbn/9780756404079-M.jpg"
goodreads: "https://www.goodreads.com/book/show/186074"
year: 2027
status:
order: 13
favorite:
---
An optional review. Leave empty for none.
```

- `order`: higher is higher on the page. Give a newly finished book a number
  above the current highest.
- While reading it: `status: reading` and leave `year:` blank.
- `favorite: 1`, `2`, ... puts it on the shelf at the top. Four fits well.
- A blank `cover` shows a plain box. Check a looked-up cover really is your
  edition.

The easiest way to add a book is to paste its Goodreads link into a chat with
Claude, with the year you finished it.

## 7. Films (from Letterboxd)

Log a film on Letterboxd **with a date** and it appears at `/films/` by itself,
within a day. Once a morning (06:47 in India) GitHub reads your public feed and
adds what is new. Films only marked as watched or rated are not in the feed:
those from your export are listed without a date under **Before Apr 2020**, and
new ones of that kind need a fresh export.

- Each film is listed once, with your latest diary entry and its review.
- To fetch at once: on GitHub, **Actions** → **Update films** → **Run workflow**.
- The four favourites are in `_data/film_favourites.yml`; edit them by hand.
  `poster:` there is the web address of a picture.
- Don't edit `_data/films.json` or `_films/`; the job writes them.
- The feed holds only your latest ten entries. If you log more than ten in a
  day, change an old entry or delete one, download a fresh export (Letterboxd →
  Settings → Data) and ask for it to be brought in.
- GitHub pauses the job if nothing in the site changes for 60 days, and emails
  you. Switch it back on under **Actions** → **Update films**.

## 8. Previewing

```bash
jekyll _3.10.0_ serve
```

Then open `http://127.0.0.1:4000`; press Ctrl+C to stop. Keep the
`_3.10.0_` (with underscores): it is the version GitHub uses, and the newer one
on this Mac mis-orders collections.

To see it on your phone (same Wi-Fi), run
`jekyll _3.10.0_ serve --host 0.0.0.0` and open
`http://<your Mac's address>:4000`; `ipconfig getifaddr en0` prints the
address.
