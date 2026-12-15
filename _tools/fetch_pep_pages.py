#!/usr/bin/env python3
"""按需抓人教电子课本页图，落到 books/<册号>/hi/NNN.jpg（纯标准库，Win/mac/Linux 都能跑）。

数据：本目录下 pep_need_pages.json（每册要哪几页）、pep_books.json（册号→人教书号）
用法：python3 fetch_pep_pages.py            # 全部
      python3 fetch_pep_pages.py --book huaxue-9s
      python3 fetch_pep_pages.py --limit 50
      python3 fetch_pep_pages.py --dry

注意：
1) 必须带 Referer: https://book.pep.com.cn/<书号>/，否则 302/403；
2) 同一出口连续抓几十页会被软封（返回 10 KB HTML，状态仍 200），脚本会自动退避；
   换一个网络出口（比如家里电脑）通常立刻可用。
"""
import argparse, io, json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NEED = os.path.join(HERE, "pep_need_pages.json")
PEP = os.path.join(HERE, "pep_books.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

LARGE_DEAD = set()  # 整册没有 large 尺寸（404 HTML），确认后直走 mobile

def _get(url, referer):
    req = urllib.request.Request(url, headers={"Referer": referer, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def fetch(bid, page, tries=2):
    """large 优先；404（如九下）或失败时回退 mobile。返回图片字节或 None。"""
    referer = f"https://book.pep.com.cn/{bid}/"
    sizes = ("mobile",) if bid in LARGE_DEAD else ("large", "mobile")
    for size in sizes:
        url = f"https://book.pep.com.cn/{bid}/files/{size}/{page}.jpg"
        for i in range(tries):
            try:
                data = _get(url, referer)
                if data[:2] == b"\xff\xd8":
                    if size != "large":
                        print(f"  mobile 回退 p{page}（{len(data)}B）", flush=True)
                    return data
                # 人教 404 是约 1.7KB 的 GB2312 HTML；标记该册 large 缺失，不再重试
                if size == "large" and len(data) < 4000 and b"404" in data:
                    LARGE_DEAD.add(bid)
                    print(f"  {bid} 无 large 尺寸，后续用 mobile", flush=True)
                    break
                wait = 8 * (i + 1)
                print(f"  非图片 {size} p{page} 第{i+1}次 {len(data)}B，等{wait}s", flush=True)
            except Exception as e:
                wait = 8 * (i + 1)
                print(f"  异常 {size} p{page} 第{i+1}次 {type(e).__name__}，等{wait}s", flush=True)
            time.sleep(wait)
    return None

def shrink(data, width=1400, quality=82):
    try:
        from PIL import Image
    except ImportError:
        return data
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    if w > width:
        im = im.resize((width, int(h * width / w)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    need = json.load(open(NEED, encoding="utf-8"))
    pep = json.load(open(PEP, encoding="utf-8"))
    books = [a.book] if a.book else list(need)
    done = 0
    for mine in books:
        bid = (pep.get(mine) or {}).get("p")
        if not bid:
            print("跳过（没有书号）", mine); continue
        pages = need[mine]
        outdir = os.path.join(ROOT, "books", mine, "hi")
        os.makedirs(outdir, exist_ok=True)
        todo = [p for p in pages if not (os.path.exists(os.path.join(outdir, f"{p:03d}.jpg"))
                                         and os.path.getsize(os.path.join(outdir, f"{p:03d}.jpg")) > 8000)]
        print(f"{mine}: 共 {len(pages)} 页，缺 {len(todo)} 页", flush=True)
        for p in todo:
            if a.dry:
                print("  would fetch", mine, p); continue
            data = fetch(bid, p)
            if not data:
                print(f"  跳过 {mine} p{p}（稍后重跑本页即可）", flush=True); continue
            with open(os.path.join(outdir, f"{p:03d}.jpg"), "wb") as f:
                f.write(shrink(data))
            done += 1
            if done % 10 == 0:
                print(f"  已存 {done} 页", flush=True)
            if a.limit and done >= a.limit:
                print("到达上限，停。"); return
            time.sleep(1.5)
    print(f"结束，新存 {done} 页")

if __name__ == "__main__":
    main()
