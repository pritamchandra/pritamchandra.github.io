# CLAUDE.md: how this site is built

Pritam Chandra's academic home page and blog. Jekyll on GitHub Pages
(`pritamchandra/pritamchandra.github.io`, deployed by pushing `main`).

Pritam is not a developer. Anything he adds must be Markdown or simple YAML,
never templates; explain choices briefly. `EDITING-GUIDE.md` is his manual, so
keep it true when behaviour changes. The original spec and the full history of
design decisions are in this file's git history (before December 2026).

## Ground rules

- Stock Jekyll only: no plugins, no npm, no CDN. Fonts and KaTeX are served
  from the repository.
- One GitHub Action, approved by Pritam (December 2026):
  `.github/workflows/films.yml` runs `_tools/letterboxd.py feed` daily and
  commits new films to `main`. **Run `git pull --rebase` before pushing.** Add
  no other Actions without asking.
- Build with **`jekyll _3.10.0_ build`** (GitHub Pages' version). The default
  `jekyll` on this machine is 4.x, which gives undated collection pieces
  today's date and reorders them. If the shell can't find `jekyll`, run it
  through `zsh -ic "..."`, which loads the Ruby set in `~/.zshrc`.
- `timezone: Asia/Kolkata` is set so a post dated "today" isn't skipped by
  GitHub's UTC servers.
- Never invent personal facts (dates, years, links, lyrics, chords). Leave a
  blank or a TODO and say so.
- `for_later/` is excluded from the build. Retire files into it rather than
  deleting Pritam's material.
- Commit and push only when asked.

## Design (chosen by Pritam; change only on request)

- Plain white page; in dark mode a warm near-black (`#171612`) with white text.
- One serif (self-hosted Source Serif 4, unmodified, so real small caps work).
  Sans only in the small top-bar buttons, which are bare symbols with no
  border or background; the menu symbol is raised to sit level with the name
  or the 1/ε mark.
- Running text on posts, collections and reviews is a little roomier (1.59
  line height) than elsewhere (1.48).
- Margins and columns keep their normal size when the reader changes text size
  (`--ui`). The top bar follows the text (`--bar-em`): the name is the size of
  the body text and everything in the bar is sized from it (capped on narrow
  phones so that it fits). On blog pages the 1/ε mark is the way back to all posts.
  The name or mark is link-coloured only where it leads somewhere else.
- Titles in lists navy, other links slate (both the original blue in dark
  mode). No underlines.
- No rules, pills, icons or boxes. The exceptions: maths theorem boxes (one
  plain single-line border, label inside; algorithms add the class
  `algorithm` and are upright, not italic) and tables.
- Every page uses the same grid: a 10.15rem sidebar column and a text column of
  at most 640px. The home page alone has a wider gap between the two (double
  the visible space elsewhere), so its page is that much wider. Posts,
  collections and reviews run slightly wider (half the right margin). No photo.
- On wide screens the sidebar starts hidden. The menu button shows it and
  **nothing may move**: not the text, not the top bar. On phones the same
  element is the slide-in menu.
- Headings bold at text size. "Contents", "Timeline", "Tags", "Links" in small
  caps. Chapter titles in collections in small caps.
- Home: opens with About only; the sidebar (Contents, then Links with CV first)
  and the sections appear with the menu button or the word "menu". No footer.
  Lists are numbered with the oldest as 1. On phones one section at a time,
  About by default, with an extra "All" entry (phones only) for everything.
  Text starts at 120% on wide screens and 110% on phones.
- Blog home: two columns; posts always visible; only the sidebar (filter,
  Timeline, Tags) hides. Fish drawing (the second fish from the left swims the
  other way), the Ezra quotation set right of centre, then "Homepage" and
  "Reading List". Entries are not numbered. Text starts at 120% on wide
  screens and 110% on phones.
- Films: the four favourites (posters, or the name where there is none), then
  every logged film, one numbered line each (date and review drop underneath
  only when they don't fit), then a "Before Apr 2020" group (heading in italics, not bold; marked watched,
  never logged; no date; "< 2020" in the side panel, which has no heading).
  Links to the page read "Film reviews". No "All films" heading. Dates are "Dec 2026", "Review" is italic,
  no rating; serial numbers are right-aligned, the widest flush with the
  headings; a link shows only reviewed films. Reviews are justified, with the
  poster beside the title.
- Other pages end with *Jesu Juva* (no copyright line).

## Layout of the code

- `assets/css/main.css`: the whole design, one file, in sections. Colours and
  widths are custom properties at the top; the dark palette appears twice and
  both copies must match.
- `assets/js/main.js`: theme, text size, sidebar, home sections, filters, share,
  verse popups, KaTeX. Without JavaScript everything is visible.
- `_layouts/default.html`: head, top bar, scripts. Its inline head script
  applies saved theme/size and the home section before first paint.
- `_layouts/`: `home`, `blog-home`, `book` (collections), `post`, `tag`,
  `reading`, `reading-review`, `films`, `film-review`.
- `_includes/`: `entry` (list item on blog home and tag pages), `all-entries`
  (the posts-and-collections list behind them), `work-list` and `year-line`
  (home lists), `teaching-description.md` (Pritam's text), `book-data` /
  `book-toc` / `book-piece`, `meta-line` / `tag-links` / `share-link`, `nav`,
  `drawer-close`, `footer`, `audio-player`.
- Each sidebar is written once, in its layout. There is no separate drawer.
- Site icon: `favicon.ico`, `assets/img/favicon.svg` and
  `assets/img/apple-touch-icon.png` are the 1/ε mark, drawn from the italic
  font's outlines. Redraw them if the mark changes.

Adding a home-page section means: `home.html` (section and Contents link), the
name list in `default.html`'s head script, and the "one section at a time"
selectors in `main.css`.

## Content model

- **Posts** (`_posts/`): front matter `title`, `tags`, `date`, `preview`;
  optional `subtitle`, `note`, `align`, `thumbnail`, `audio_*`.
- **Collections:** `blog/<slug>/index.md` (`layout: book`, `book_slug`) plus
  pieces in `_books/` (`output: false`; they render only on the collection
  page). Pieces with a `date` sort first, newest first; the rest by `order`.
  Chapters come from `_data/books/<slug>-chapters.yml`; its list order is the
  page order, and printed numerals come from position, not `number`.
- **Handwritten notes:** `assets/notes/hndw/` holds web copies only. Run
  `python3 _tools/shrink_notes.py <file>` on any new one before committing; it
  moves the original to `for_later/hndw-originals/` (gitignored). Never commit a
  full-size original. Chapter topics for bookmarks that are bare numbers live in
  `_tools/chapter_titles.json`; add new chapters there (read the pages first),
  then run the script with `--titles` if the copy already exists.
- **Films:** `_data/films.json` (the list) and `_films/` (one file per review)
  are written by `_tools/letterboxd.py`; don't hand-edit. `feed` mode adds the
  latest ten entries of the public feed; `export <zip>` rebuilds from a
  Letterboxd export (never commit the zip: it holds private profile data).
  `_data/film_favourites.yml` is editable by hand. Older films have no posters
  yet (the export has none). Film pages carry `no-math`, so `$` stays a dollar.
- **Tags:** matched as exact strings; each needs `blog/tag/<slugified>/index.md`
  whose `tag:` and `title:` use the same spelling.
- **Reading list:** `_reading/` (outputs a page each; the list links to it only
  if the body isn't empty). Covers are hotlinked from Open Library.
- Optional template fields need an `{% if %}`: an empty string is truthy in
  Liquid, so content should leave blank keys as `key:`.

## Traps already hit

- **Saved stylesheets:** GitHub Pages lets browsers keep files for ten
  minutes, so a new page can meet an old `main.css` and look wrecked.
  `default.html` adds the build time to the CSS and JS addresses; keep it.
- **Nothing may spill sideways**, at any width or text size: long words break;
  display maths, code blocks, tables (`main.js` wraps each in `.scroll-x`) and
  long inline formulas (`.katex-long`) scroll by themselves. Check a new kind
  of wide content at the largest text size on a narrow screen.
- **kramdown and inline math:** in bare `$...$`, kramdown eats `\# \! \{ \}`
  and may read paired `*` or `|` as emphasis or tables. Raw `<div>` blocks are
  safe. A Markdown numbered list breaks if a step contains a block element;
  write that list in HTML.
- **KaTeX** adds `class="tag"` to equation numbers: never style a bare `.tag`.
  It inherits `text-transform` and letter spacing from the text around it, so
  `.katex` resets both.
- A broken KaTeX font doesn't error; delimiters just render at the wrong size.
  Keep all of `assets/vendor/katex/fonts/`.
- **Wide equations:** centred when they fit, flush-left and scrolling when not
  (`.katex-overflowing`, set in `main.js`; observe the inner `.katex`).
- `[hidden]` is forced to `display: none` in the CSS; keep that rule.
- **Audio** must be a fast-start AAC file (`afinfo` shows "not optimized" if
  not; convert with `afconvert -f m4af -d aac`).
- Self-hosted video must be H.264, not iPhone HEVC.
- Heading levels: one `h1` per page; chapter titles `h2`, their pieces `h3`;
  pieces in a chapterless collection are `h2`.
- Bible verses in `_data/bible_verses.yml` are NIV, quoted under the terms
  noted at the top of that file.

## Checking a change

There is no test suite. Build with 3.10.0, serve `_site/`, and look at: the home
page (closed, menu open, and on a phone width), the blog home, a collection
with chapters, the maths post, a song post, the reading list and a tag page, in
light and dark.
