import os,time,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
bid="1342001302241"
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")
outdir=os.path.join(ROOT,"books","huaxue-9x","hi")

def get(url):
    req=urllib.request.Request(url,headers={"Referer":"https://book.pep.com.cn/%s/"%bid,"User-Agent":UA})
    return urllib.request.urlopen(req,timeout=40).read()

def one(page):
    dst=os.path.join(outdir,"%03d.jpg"%page)
    if os.path.exists(dst): return True
    for attempt in range(6):
        for size in ("mobile","large"):
            try:
                d=get("https://book.pep.com.cn/%s/files/%s/%d.jpg"%(bid,size,page))
            except Exception:
                continue
            if d[:2]==b"\xff\xd8":
                open(dst,"wb").write(d); return True
        time.sleep(20+attempt*10)
    return False

if __name__=="__main__":
    todo=[p for p in range(1,135) if not os.path.exists(os.path.join(outdir,"%03d.jpg"%p))]
    print("retry",len(todo),flush=True)
    for p in todo:
        r=one(p); print(("ok" if r else "FAIL"),p,flush=True)
        time.sleep(2.5)
    left=[p for p in range(1,135) if not os.path.exists(os.path.join(outdir,"%03d.jpg"%p))]
    print("LEFT",left,flush=True)
