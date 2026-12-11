from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import merge_m3u as m

root=Path('C:/Users/Sresht/Documents')
mapping={
 'english': {'Premium Movies':'English Movies','English Movies':'English Movies','English Infotainment':'Knowledge','English Lifestyle':'Lifestyle','Kids;Animation':'Kids'},
 'hindi': {'Entertainment':'Hindi Entertainment','Movies':'Movies','Music':'Hindi Music','Entertainment / Kids':'Kids'},
}
pending={}
counts=Counter()
for language in ['indian_south','english','hindi']:
    for entry in m.parse((root/(language+'_channels.m3u')).read_text(encoding='utf-8-sig')):
        category='South Indian' if language=='indian_south' else mapping[language][entry.attrs.get('group-title','')]
        entry.attrs['group-title']=category
        pending.setdefault(category,[]).append(entry)
        counts[category]+=1
for category,entries in pending.items():
    path=m.ROOT/'sources'/m.SOURCES[category]
    old=m.parse(path.read_text(encoding='utf-8-sig')) if path.exists() else []
    seen={e.url for e in old}
    added=[]
    for entry in entries:
        if entry.url not in seen:
            seen.add(entry.url)
            added.append(entry)
    path.write_text(m.render(old+added),encoding='utf-8')
    print(category,'supplied',counts[category],'new streams',len(added))
m.merge_playlists()
