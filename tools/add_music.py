import concurrent.futures, urllib.request, urllib.parse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import merge_m3u as m

def get(url, limit=1000000):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=15) as r:
        return r.url, r.read(limit)

def check(e):
    try:
        url=e.url
        for _ in range(5):
            url, data=get(url)
            text=data.decode('utf-8-sig')
            if not text.startswith('#EXTM3U'): raise ValueError('Not HLS')
            links=[s.strip() for s in text.splitlines() if s.strip() and not s.startswith('#')]
            target=urllib.parse.urljoin(url,links[0])
            if '#EXTINF:' in text:
                _, segment=get(target,4096)
                if not segment: raise ValueError('Empty segment')
                get(e.attrs['tvg-logo'],4096)
                return e
            url=target
    except Exception as ex:
        print(e.name, 'FAILED', str(ex),flush=True)
    return None

if __name__=='__main__':
    path=m.ROOT/'sources/english_music.m3u'
    current=path.read_text(encoding='utf-8')
    ids={'Vevo70s.us','Vevo80s.us','Vevo90s.us','Vevo2K.us','VevoCountry.us','VevoRnB.us','VevoRock.us','XITEHits.us','StingrayDJAZZ.ca','StingrayKaraoke.ca'}
    _,data=get('https://iptv-org.github.io/iptv/categories/music.m3u',5000000)
    candidates=[e for e in m.parse(data.decode('utf-8-sig')) if e.attrs.get('tvg-id','').split('@')[0] in ids and e.url not in current]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        good=[e for e in pool.map(check,candidates) if e]
    for e in good:
        e.attrs['group-title']='English Music'
        e.attrs['tvg-language']='English'
        attrs=' '.join(f'{k}="{v}"' for k,v in e.attrs.items())
        current+=f'\n#EXTINF:-1 {attrs},{e.name}\n{e.url}\n'
        print('ADDED',e.name,flush=True)
    if good: path.write_text(current,encoding='utf-8')
