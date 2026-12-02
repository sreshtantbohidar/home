import concurrent.futures, urllib.request, urllib.parse, json
CANDIDATES = [
('Bharat24','Hindi','https://cdn.ottlive.co.in/bharat24/index.m3u8'),
('CNBC Awaaz','Hindi','https://n18syndication.akamaized.net/bpk-tv/CNBC_Awaaz_NW18_MOB/output01/master.m3u8'),
('CNBC TV18','English','https://n18syndication.akamaized.net/bpk-tv/CNBC_TV18_NW18_MOB/output01/index.m3u8'),
('Good News Today','Hindi','https://cc-89m9zu7a2upfe.akamaized.net/hls/live/2016145/gnt/gntlive/playlist.m3u8'),
('News Nation','Hindi','https://nn-khabriyatv.originein.in/nntv/national/master_nnna_khabriyatv.m3u8'),
('Times Now Navbharat','Hindi','https://dztlhgid9me95.cloudfront.net/live-tv/Vidgyor/navbharat/navbharat_master.m3u8'),
('TV9 Bharatvarsh','Hindi','https://bharatvarshnews9.akamaized.net/ts-ap-s1-n1/playlist/amg01106-amg01106c2-amgplt0844/playlist.m3u8'),
('France 24 English','English','https://live.france24.com/hls/live/2037218/F24_EN_HI_HLS/master_2300.m3u8'),
('Al Jazeera English','English','https://live-hls-web-aje.getaj.net/AJE/index.m3u8'),
('NHK World Japan','English','https://nhkworld-tv.akamaized.net/hls/live/2115641/nhkworld-tv/index.m3u8'),
]
def check(c):
 name,language,url=c
 try:
  current=url
  for _ in range(5):
   with urllib.request.urlopen(urllib.request.Request(current,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r:
    body=r.read(250000); current=r.url
   text=body.decode('utf-8')
   assert text.startswith('#EXTM3U')
   links=[x.strip() for x in text.splitlines() if x.strip() and not x.startswith('#')]
   target=urllib.parse.urljoin(current,links[0])
   if '#EXTINF:' in text:
    with urllib.request.urlopen(urllib.request.Request(target,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r: assert len(r.read(4096))>0
    return dict(name=name,language=language,url=url,ok=True)
   current=target
  raise ValueError('No media playlist')
 except Exception as e: return dict(name=name,language=language,url=url,ok=False,error=str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
  for result in pool.map(check,CANDIDATES): print(json.dumps(result),flush=True)
