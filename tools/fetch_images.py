"""Download every Squarespace image, resize to max 1600px, save under assets/img/. Writes a url->local map."""
import json, hashlib, os, re, subprocess, io, sys
from urllib.parse import unquote
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

src_list, outdir, mapfile = sys.argv[1], sys.argv[2], sys.argv[3]
urls = json.load(open(src_list))
os.makedirs(outdir, exist_ok=True)

def local_name(u):
    base = unquote(u.rsplit('/', 1)[-1])
    stem, _, ext = base.rpartition('.')
    if not stem: stem, ext = base, 'jpg'
    stem = re.sub(r'[^A-Za-z0-9_-]+', '-', stem).strip('-').lower()[:50] or 'img'
    h = hashlib.md5(u.encode()).hexdigest()[:8]
    ext = ext.lower()
    if ext not in ('jpg', 'jpeg', 'png', 'gif', 'webp', 'svg'): ext = 'jpg'
    return f'{stem}-{h}.{ext}'

def get(u):
    name = local_name(u)
    path = os.path.join(outdir, name)
    if os.path.exists(path): return u, name, 'cached'
    q = '' if name.endswith(('.gif', '.svg')) else '?format=2500w'
    r = subprocess.run(['curl', '-sfL', '--max-time', '60', u + q], capture_output=True)
    data = r.stdout
    if r.returncode != 0 or not data:
        r = subprocess.run(['curl', '-sfL', '--max-time', '60', u], capture_output=True); data = r.stdout
        if r.returncode != 0 or not data: return u, None, 'FAIL'
    if name.endswith(('.gif', '.svg')):
        open(path, 'wb').write(data); return u, name, 'raw'
    try:
        im = Image.open(io.BytesIO(data)); im = ImageOps.exif_transpose(im)
        im.thumbnail((1600, 1600))
        if name.endswith('.png'):
            if im.mode not in ('RGBA', 'LA', 'P'):
                name = name[:-4] + '.jpg'; path = os.path.join(outdir, name)
                im.convert('RGB').save(path, 'JPEG', quality=80, optimize=True, progressive=True)
            else:
                im.save(path, 'PNG', optimize=True)
        elif name.endswith('.webp'):
            im.save(path, 'WEBP', quality=80)
        else:
            im.convert('RGB').save(path, 'JPEG', quality=80, optimize=True, progressive=True)
    except Exception as e:
        open(path, 'wb').write(data); return u, name, f'raw ({e})'
    return u, name, 'ok'

m = {}
with ThreadPoolExecutor(12) as ex:
    for u, name, st in ex.map(get, urls):
        if name: m[u] = name
        if st not in ('ok', 'cached'): print(st, u)
json.dump(m, open(mapfile, 'w'), indent=0)
print('downloaded', len(m), 'of', len(urls))
