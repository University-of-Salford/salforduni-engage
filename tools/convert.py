"""Convert scraped Squarespace content into clean HTML fragments for Jekyll."""
import re, json, html as H
from bs4 import BeautifulSoup, NavigableString, Comment

IMG_URLS = set()
KEEP_TAGS = {'h1','h2','h3','h4','h5','h6','p','a','em','strong','b','i','u','ul','ol','li',
             'blockquote','br','sup','sub','code','pre','table','thead','tbody','tr','td','th','s','span','figure','img','figcaption'}

def img_url(u):
    if not u: return None
    u = u.split('?')[0]
    if u.startswith('//'): u = 'https:' + u
    if 'squarespace' in u or 'sqspcdn' in u:
        IMG_URLS.add(u)
    return u

def clean_rich(node):
    """Clean an sqs-html-content node: strip attributes, keep simple tags."""
    for c in node.find_all(string=lambda t: isinstance(t, Comment)): c.extract()
    for t in node.find_all(['style','script']): t.decompose()
    for t in list(node.find_all(True)):
        if t.name not in KEEP_TAGS:
            t.unwrap(); continue
        attrs = {}
        if t.name == 'a' and t.get('href'):
            attrs['href'] = t['href']
            if t.get('target') == '_blank': attrs['target'] = '_blank'; attrs['rel'] = 'noopener'
        if t.name == 'img':
            src = img_url(t.get('data-src') or t.get('data-image') or t.get('src'))
            if src: attrs['src'] = src; attrs['alt'] = t.get('alt','')
        t.attrs = attrs
        if t.name == 'span': t.unwrap()
    out = ''.join(str(c) for c in node.contents).strip()
    out = re.sub(r'<p>\s*(<br/?>)?\s*</p>', '', out)
    out = out.replace('<p></p>', '')
    return out

def image_block(b):
    img = b.find('img')
    if not img: return ''
    src = img_url(img.get('data-src') or img.get('data-image') or img.get('src'))
    if not src: return ''
    alt = H.escape(img.get('alt') or '', quote=True)
    cap = b.select_one('.image-caption, figcaption')
    capt = clean_rich(cap) if cap else ''
    link = None
    a = b.find('a', href=True)
    if a and not a['href'].startswith('#'): link = a['href']
    title = b.select_one('.image-title')
    titl = title.get_text(' ', strip=True) if title else ''
    fig = f'<img src="{src}" alt="{alt}" loading="lazy">'
    if link: fig = f'<a href="{H.escape(link, quote=True)}">{fig}</a>'
    extra = ''
    if titl: extra += f'<strong>{H.escape(titl)}</strong>'
    if capt: extra += capt
    return f'<figure class="fig">{fig}' + (f'<figcaption>{extra}</figcaption>' if extra else '') + '</figure>'

def video_block(b):
    w = b.find(attrs={'data-html': True})
    if not w: return ''
    inner = BeautifulSoup(w['data-html'], 'lxml')
    ifr = inner.find('iframe')
    if not ifr or not ifr.get('src'): return ''
    src = ifr['src']
    if src.startswith('//'): src = 'https:' + src
    title = H.escape(ifr.get('title') or 'Video', quote=True)
    return f'<div class="embed"><iframe src="{src}" title="{title}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>'

def code_block(b):
    c = b.select_one('.sqs-code-container') or b.select_one('.sqs-block-content')
    if not c: return ''
    for t in c.find_all('style'): t.decompose()
    raw = ''.join(str(x) for x in c.contents).strip()
    if not raw: return ''
    return f'<div class="raw-embed">{raw}</div>'

def embed_block(b):
    w = b.find(attrs={'data-html': True})
    if w:
        return f'<div class="raw-embed">{w["data-html"]}</div>'
    ifr = b.find('iframe')
    if ifr: return f'<div class="embed">{ifr}</div>'
    return code_block(b)

def button_block(b):
    a = b.find('a', href=True)
    if not a: return ''
    return f'<p class="btn-row"><a class="btn" href="{H.escape(a["href"], quote=True)}">{H.escape(a.get_text(" ", strip=True))}</a></p>'

def gallery_block(b):
    imgs = []
    seen = set()
    for img in b.find_all('img'):
        src = img_url(img.get('data-src') or img.get('data-image') or img.get('src'))
        if src and src not in seen:
            seen.add(src); imgs.append((src, img.get('alt','')))
    if not imgs: return ''
    cells = ''.join(f'<figure><img src="{s}" alt="{H.escape(a, quote=True)}" loading="lazy"></figure>' for s, a in imgs)
    return f'<div class="gallery">{cells}</div>'

def audio_block(b):
    a = b.find(attrs={'data-url': True})
    src = a['data-url'] if a else None
    if not src:
        au = b.find('audio')
        src = au.get('src') if au else None
    if not src: return ''
    t = b.select_one('.title, .track-name')
    title = H.escape(t.get_text(strip=True)) if t else ''
    return f'<figure class="audio">{("<figcaption>"+title+"</figcaption>") if title else ""}<audio controls preload="none" src="{src}"></audio></figure>'

def quote_block(b):
    q = b.find('blockquote') or b.select_one('.sqs-block-content')
    if not q: return ''
    return f'<blockquote>{clean_rich(q)}</blockquote>'

def block_to_html(b):
    name = b.get('data-definition-name') or ''
    cls = b.get('class', [])
    if 'html' in name or 'html-block' in cls:
        c = b.select_one('.sqs-html-content')
        return clean_rich(c) if c else ''
    if 'imageLayout' in name or 'image-block' in cls: return image_block(b)
    if 'video' in name or 'video-block' in cls: return video_block(b)
    if 'button' in name: return button_block(b)
    if 'code' in name or 'code-block' in cls: return code_block(b)
    if 'embed' in name or 'soundcloud' in ' '.join(cls) or 'embed-block' in cls: return embed_block(b)
    if 'horizontalrule' in name: return '<hr>'
    if 'gallery' in ' '.join(cls) or 'gallery' in name: return gallery_block(b)
    if 'audio' in name: return audio_block(b)
    if 'quote' in name: return quote_block(b)
    if 'stack' in name:
        kids = [k for k in b.select('.sqs-block') if k.find_parent(class_='sqs-block') is b]
        return '\n'.join(h for h in (block_to_html(k) for k in kids) if h.strip())
    if 'form' in name: return '<p class="note">This page used to have a form. Please <a href="/connect-here">get in touch</a> instead.</p>'
    return ''  # spacer, summary, socialLinks, stack

def leaf_blocks(root):
    """Blocks in document order, skipping blocks nested inside other blocks."""
    out = []
    for b in root.select('.sqs-block'):
        if b.find_parent(class_='sqs-block'): continue
        out.append(b)
    return out

def fragment_to_html(fragment_html):
    s = BeautifulSoup(fragment_html or '', 'lxml')
    parts = [block_to_html(b) for b in leaf_blocks(s)]
    return '\n'.join(p for p in parts if p.strip())

def page_to_html(page_html):
    s = BeautifulSoup(page_html, 'lxml')
    main = s.find('main') or s
    sections = main.select('section.page-section')
    out = []
    for sec in sections:
        bg = sec.select_one('.section-background img')
        parts = []
        if bg:
            src = img_url(bg.get('data-src') or bg.get('data-image') or bg.get('src'))
            if src: parts.append(f'<figure class="fig banner"><img src="{src}" alt="" loading="lazy"></figure>')
        for b in leaf_blocks(sec):
            h = block_to_html(b)
            if h.strip(): parts.append(h)
        if parts: out.append('<section class="block">\n' + '\n'.join(parts) + '\n</section>')
    if not out:  # classic layout without sections
        return fragment_to_html(str(main))
    return '\n'.join(out)
