import os,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
bid="1342001302241"
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
outdir=os.path.join(ROOT,"books","huaxue-9x","hi")

def get(url):
    req=urllib.request.Request(url,headers={"Referer":"https://book.pep.com.cn/%s/"%bid,"User-Agent":UA})
    return urllib.request.urlopen(req,timeout=40).read()

def one(page):
    dst=os.path.join(outdir,"%03d.jpg"%page)
    if os.path.exists(dst): return ("skip",page)
    for attempt in range(3):
        for size in ("large","mobile"):
            try:
                d=get("https://book.pep.com.cn/%s/files/%s/%d.jpg"%(bid,size,page))
            except Exception:
                continue
            if d[:2]==b"\xff\xd8":
                open(dst,"wb").write(d)
                return ("ok" if size=="large" else "okm",page)
        time.sleep(4*(attempt+1))
    return ("fail",page)

if __name__=="__main__":
    want=[p for p in range(1,135) if not os.path.exists(os.path.join(outdir,"%03d.jpg"%p))]
    print("need",len(want),flush=True)
    res=[]
    with ThreadPoolExecutor(max_workers=5) as ex:
        for r in ex.map(one,want):
            res.append(r); print(r,flush=True)
    print("FAILS",[p for s,p in res if s=="fail"],flush=True)
