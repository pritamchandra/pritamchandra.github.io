# Makes a web-sized copy of a handwritten-notes PDF. Every page becomes a
# 140 dpi image with few colours; bookmarks are kept.
#
#   python3 _tools/shrink_notes.py assets/notes/hndw/hndw-xx-26.pdf
#
# The full-size original moves to for_later/hndw-originals/ (never uploaded)
# and the small copy takes its place. Needs PyMuPDF and Pillow.
#
# A bookmark that is only a chapter number gets its topic from
# chapter_titles.json, in the original and in the copy. To name chapters
# without making a new copy:
#
#   python3 _tools/shrink_notes.py --titles assets/notes/hndw/hndw-xx-26.pdf
import io, json, pathlib, shutil, sys
import pymupdf
from PIL import Image, ImageChops, ImageStat

MARK = 'web copy'


def picture(page, dpi):
    px = page.get_pixmap(dpi=dpi, alpha=False)
    return Image.frombytes('RGB', (px.width, px.height), px.samples)


def colour_error(im, q):
    """How far coloured ink drifts from its original colour."""
    r, g, b = im.split()
    hi = ImageChops.lighter(ImageChops.lighter(r, g), b)
    lo = ImageChops.darker(ImageChops.darker(r, g), b)
    mask = ImageChops.subtract(hi, lo).point(lambda v: 255 if v > 70 else 0)
    if mask.histogram()[255] < 80:          # no coloured ink to speak of
        return 0.0
    diff = ImageChops.difference(im, q.convert('RGB'))
    return sum(ImageStat.Stat(diff, mask).mean) / 3


def name_chapters(path):
    """Adds topics to numbered bookmarks. The pages themselves are not rewritten."""
    listed = json.loads((pathlib.Path(__file__).parent / 'chapter_titles.json').read_text())
    info = listed.get(path.name)
    if not info:
        return
    d = pymupdf.open(path)
    toc = [[level, f'{t} {info["chapters"][t]}' if t in info['chapters'] else t, page]
           for level, t, page in d.get_toc()]
    meta = d.metadata
    if toc == d.get_toc() and meta.get('title') == info['title']:
        return
    d.set_toc(toc)
    d.set_metadata(dict(meta, title=info['title']))
    d.saveIncr()


def shrink(src, out):
    d, new = pymupdf.open(src), pymupdf.open()
    for page in d:
        # oversized pages (photographed sheets) are never wider than 1654 px
        im = picture(page, min(140, int(1654 * 72 / page.rect.width)))
        # not the default (median cut), which can turn a little red ink grey
        q = im.quantize(32, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        err = colour_error(im, q)
        if err > 22:
            for method, n in ((Image.Quantize.FASTOCTREE, 256), (Image.Quantize.MAXCOVERAGE, 128)):
                alt = im.quantize(n, method=method, dither=Image.Dither.NONE)
                if colour_error(im, alt) < err:
                    q, err = alt, colour_error(im, alt)
        buf = io.BytesIO()
        q.save(buf, 'PNG', optimize=True)
        whole = pymupdf.Rect(0, 0, page.rect.width, page.rect.height)
        new.new_page(width=whole.width, height=whole.height).insert_image(whole, stream=buf.getvalue())
    new.set_toc(d.get_toc())
    new.set_metadata({'title': d.metadata.get('title') or '', 'keywords': MARK})
    new.save(out, garbage=3, deflate=True)


if __name__ == '__main__':
    here = pathlib.Path(__file__).resolve().parent.parent
    titles_only = '--titles' in sys.argv
    for name in [a for a in sys.argv[1:] if a != '--titles']:
        path = pathlib.Path(name).resolve()
        original = here / 'for_later' / 'hndw-originals' / path.name
        if titles_only:
            for p in (path, original):
                if p.exists():
                    name_chapters(p)
            continue
        if pymupdf.open(path).metadata.get('keywords') == MARK:
            print(f'{path.name}: already a small copy, left alone')
            continue
        original.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(path, original)
        name_chapters(original)
        shrink(original, path)
        print(f'{path.name}: {original.stat().st_size / 1e6:.0f} MB -> {path.stat().st_size / 1e6:.0f} MB')
