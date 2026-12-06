"""Generate Jekyll content files from the scraped + converted Squarespace data."""
import json, re, os, html as H
from datetime import datetime, timezone
from bs4 import BeautifulSoup

S = '/home/claude/scrape'; OUT = '/home/claude/site'
imgmap = json.load(open(f'{S}/imgmap.json'))
pages_meta = json.load(open(f'{S}/pages.json'))
pages_conv = json.load(open(f'{S}/pages_conv.json'))
posts_conv = json.load(open(f'{S}/posts_conv.json'))
diary = json.load(open(f'{S}/posts.json'))
archive = json.load(open(f'{S}/archive_posts.json'))

BASE = '{{ site.baseurl }}'

def demote_long_headings(h):
    def f(m):
        inner = m.group(2)
        t = re.sub(r'<[^>]+>', '', inner)
        if len(t.strip()) > 120:
            return f'<p class="lead">{inner}</p>'
        return m.group(0)
    return re.sub(r'<(h[2-4])>(.*?)</\1>', f, h, flags=re.S)

def localize(h):
    h = demote_long_headings(h)
    h = h.replace('{{', "{{ '{{' }}").replace('{%', "{{ '{%' }}")
    def img(m):
        u = m.group(2).split('?')[0]
        if u.startswith('//'): u = 'https:' + u
        if u in imgmap: return f'{m.group(1)}="{BASE}/assets/img/{imgmap[u]}"'
        return m.group(0)
    h = re.sub(r'(src|data-src)="([^"]+)"', img, h)
    def link(m):
        u = m.group(1)
        p = re.sub(r'^https?://(www\.)?scicomm\.space', '', u)
        if p.startswith('/s/'): p = '/assets/files/' + p[3:]
        if p.startswith('/') and not p.startswith('//'):
            return f'href="{BASE}{p}"'
        if p == '': return f'href="{BASE}/"'
        return m.group(0)
    h = re.sub(r'href="([^"]*)"', link, h)
    return h

def y(v):  # YAML-safe scalar
    return json.dumps(v, ensure_ascii=False)

def text(h, n=None):
    t = BeautifulSoup(h or '', 'lxml').get_text(' ', strip=True)
    t = re.sub(r'\s+', ' ', t)
    if n and len(t) > n: t = t[:n].rsplit(' ', 1)[0] + '…'
    return t

def local_img(u):
    if not u: return None
    u = u.split('?')[0]
    return f'/assets/img/{imgmap[u]}' if u in imgmap else None

def first_img(h):
    m = re.search(r'src="\{\{ site.baseurl \}\}(/assets/img/[^"]+)"', h)
    return m.group(1) if m else None

def write_item(item, folder, collection_url, kind):
    body = localize(posts_conv[item['id']])
    dt = datetime.fromtimestamp(item['publishOn'] / 1000, tz=timezone.utc)
    slug = item['urlId'].split('/')[-1]
    title = H.unescape(item['title']).strip()
    image = local_img(item.get('assetUrl')) or first_img(body)
    excerpt = text(item.get('excerpt'), 220) or text(body, 220)
    fm = ['---', f'title: {y(title)}', f'date: {dt.strftime("%Y-%m-%d %H:%M:%S +0000")}',
          f'permalink: {y(item["fullUrl"])}', f'excerpt: {y(excerpt)}']
    if image: fm.append(f'image: {y(image)}')
    if item.get('tags'): fm.append(f'tags: {y(item["tags"])}')
    if item.get('categories'): fm.append(f'categories: {y(item["categories"])}')
    if kind == 'archive': fm.append('layout: post')
    fm.append('---')
    fn = f'{OUT}/{folder}/{dt.strftime("%Y-%m-%d")}-{slug[:60]}.html'
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    open(fn, 'w').write('\n'.join(fm) + '\n' + body + '\n')

for it in diary: write_item(it, '_posts', '/diary', 'diary')
for it in archive: write_item(it, '_archive', '/our-archive', 'archive')

# Pages that are replaced by generated listings or the new homepage
SKIP = {'/', '/home-2', '/diary', '/our-archive', '/archive', '/blog'}
TITLES = {}
for path, meta in pages_meta.items():
    if path in SKIP: continue
    body = localize(pages_conv[path])
    # drop leftover template placeholders (e.g. USx "Key Clients / LOGO")
    body = re.sub(r'<section class="block">\s*<pre><code>Key Clients</code></pre>.*?</section>', '', body, flags=re.S)
    title = H.unescape(meta.get('title') or path.strip('/'))
    TITLES[path] = title
    has_h1 = '<h1' in body
    image = first_img(body)
    fm = ['---', 'layout: page', f'title: {y(title)}', f'permalink: {y(path)}',
          f'description: {y(text(body, 200))}']
    if image: fm.append(f'image: {y(image)}')
    if not has_h1: fm.append('show_title: true')
    fm.append('---')
    name = path.strip('/').replace('/', '-')
    open(f'{OUT}/_pages/{name}.html' if os.path.isdir(f'{OUT}/_pages') else f'{OUT}/{name}.html', 'w').write('\n'.join(fm) + '\n' + body + '\n')

# home hero image
home_banner = re.search(r'/assets/img/[^"]+', localize(pages_conv['/']))
json.dump({'home_banner': home_banner.group(0) if home_banner else None, 'titles': TITLES}, open(f'{S}/gen_meta.json', 'w'), indent=1)
print('posts', len(diary), 'archive', len(archive), 'pages', len(TITLES), 'banner', home_banner.group(0) if home_banner else None)
