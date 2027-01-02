"""Muat turun aset CC0 Poly Haven ke cache tempatan (tidak di-commit).
  python3 ph.py tex <nama> [res]   -> tekstur PBR (diff, nor_gl, rough, arm/ao, disp)
  python3 ph.py hdri <nama> [res]  -> .hdr
  python3 ph.py model <nama> [res] -> gltf + tekstur"""
import json, os, sys, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) asset-fetch/1.0'}
CACHE = os.environ.get('PHCACHE', '/tmp/claude-0/s/511474633434/scratchpad/assets/ph')


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(path + '.part', 'wb') as o: o.write(r.read())
    os.replace(path + '.part', path)
    return path


def files(name): return json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{name}', headers=UA)))


def tex(name, res='2k'):
    f = files(name); out = {}
    for key, tag in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('AO', 'ao'), ('Displacement', 'disp'), ('arm', 'arm'), ('Metal', 'metal')):
        if key in f and res in f[key]:
            fmt = 'jpg' if 'jpg' in f[key][res] else 'png' if 'png' in f[key][res] else None
            if not fmt: continue
            u = f[key][res][fmt]['url']; out[tag] = get(u, f'{CACHE}/tex/{name}/{name}_{tag}_{res}.{fmt}')
    return out


def hdri(name, res='2k'):
    f = files(name); u = f['hdri'][res]['hdr']['url']
    return get(u, f'{CACHE}/hdri/{name}_{res}.hdr')


def model(name, res='2k'):
    f = files(name); g = f['gltf'][res]['gltf']; d = f'{CACHE}/model/{name}_{res}'
    main = get(g['url'], f'{d}/{os.path.basename(g["url"])}')
    for rel, v in g.get('include', {}).items(): get(v['url'], f'{d}/{rel}')
    return main


if __name__ == '__main__':
    kind, name = sys.argv[1], sys.argv[2]; res = sys.argv[3] if len(sys.argv) > 3 else '2k'
    print(json.dumps({'tex': tex, 'hdri': hdri, 'model': model}[kind](name, res)))
