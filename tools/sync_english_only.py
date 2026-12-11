"""Refresh English categories while preserving other published entries."""
import subprocess,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import merge_m3u as m

published=m.parse(subprocess.check_output(['git','show','origin/main:merged.m3u'],cwd=m.ROOT).decode('utf-8-sig'))
categories={'English Movies','English Music','English Entertainment'}
metadata=json.loads((m.ROOT/'channel-metadata.json').read_text(encoding='utf-8'))
replacement=[]
for category in categories:
    entries=m.parse((m.ROOT/'sources'/m.SOURCES[category]).read_text(encoding='utf-8-sig'),category)
    for entry in entries:
        entry=m.enrich(entry,metadata)
        entry.attrs.setdefault('tvg-language','English')
        replacement.append(entry)
preserved=[e for e in published if e.attrs.get('group-title') not in categories]
output=m.render(preserved+replacement)
result=m.parse(output)
assert {e.url for e in preserved} <= {e.url for e in result}
assert not ({e.url for e in result}-{e.url for e in published}-{e.url for e in replacement})
(m.ROOT/'merged.m3u').write_text(output,encoding='utf-8')
print('English entries:',len(replacement),'Total published:',len(result))
