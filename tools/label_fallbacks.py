"""Keep distinct stream URLs and label alternate feeds within each category."""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import merge_m3u as m

for category,filename in m.SOURCES.items():
    path=m.ROOT/'sources'/filename
    entries=m.parse(path.read_text(encoding='utf-8-sig'))
    seen={}
    changed=0
    for entry in entries:
        key=entry.attrs.get('tvg-id') or m.normalize(entry.name)
        if key in seen and entry.url not in seen[key]:
            number=len(seen[key])
            if 'fallback' not in entry.name.lower():
                entry.name+=f' (fallback {number})'
                changed+=1
        seen.setdefault(key,set()).add(entry.url)
    if changed:
        path.write_text(m.render(entries),encoding='utf-8')
        print(category,changed,'fallback labels')
m.merge_playlists()
