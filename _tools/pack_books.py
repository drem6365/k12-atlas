#!/usr/bin/env python3
"""把课本页图整理成网页要的目录结构。

用法：
    python3 _tools/pack_books.py <源目录> <输出目录>

源目录可以是：
  1) 离线包的 books/ 原样目录（内含 <册号>/hi/*.jpg）
  2) 一堆压缩包（*.zip），脚本会自动解压到临时目录再整理
  3) 任意按册分好文件夹的图片（文件夹名 = 册号，如 huaxue-9s）

输出：<输出目录>/books/<册号>/hi/001.jpg ... 以及 books/manifest.json
"""
import json, os, re, shutil, sys, zipfile, tempfile

BOOK_IDS = [
    "huaxue-9s", "huaxue-9x", "huaxue-hs1", "huaxue-hs2", "huaxue-hsx1", "huaxue-hsx2", "huaxue-hsx3",
    "wuli-8s", "wuli-8x", "wuli-9", "wuli-hs1", "wuli-hs2", "wuli-hs3", "wuli-hsx1", "wuli-hsx2", "wuli-hsx3",
    "shuxue-7s", "shuxue-7x", "shuxue-8s", "shuxue-8x", "shuxue-9s",
    "yingyu-7s", "yingyu-7x", "yingyu-8s", "yingyu-8x", "yingyu-9s",
    "dili-7s", "dili-8s", "dili-8x", "dili-bx1", "dili-bx2", "dili-xb1", "dili-xb2",
]
EXT = (".jpg", ".jpeg", ".png", ".webp")

def unpack(src, tmp):
    n = 0
    for root, _, files in os.walk(src):
        for f in files:
            if f.lower().endswith(".zip"):
                try:
                    with zipfile.ZipFile(os.path.join(root, f)) as z:
                        z.extractall(tmp); n += 1
                except Exception as e:
                    print("跳过压缩包", f, e)
    return n

def collect(root):
    """返回 {册号: [图片路径...]}"""
    out = {}
    for cur, dirs, files in os.walk(root):
        imgs = [os.path.join(cur, f) for f in files if f.lower().endswith(EXT)]
        if not imgs:
            continue
        tag = None
        for part in reversed(os.path.relpath(cur, root).split(os.sep)):
            if part in BOOK_IDS:
                tag = part; break
        if not tag:
            for bid in BOOK_IDS:
                if bid in cur:
                    tag = bid; break
        if tag:
            out.setdefault(tag, []).extend(imgs)
    return out

def page_no(p):
    m = re.search(r"(\d{1,4})", os.path.basename(p))
    return int(m.group(1)) if m else 0

def main():
    if len(sys.argv) < 3:
        print(__doc__); return
    src, dst = sys.argv[1], sys.argv[2]
    tmp = None
    if unpack(src, tmp := tempfile.mkdtemp()):
        print("已解压压缩包到", tmp)
    groups = collect(src)
    if tmp:
        for k, v in collect(tmp).items():
            groups.setdefault(k, []).extend(v)
    if not groups:
        print("没找到按册名分好的图片。请让文件夹名等于册号，例如 books/huaxue-9s/hi/049.jpg")
        return
    manifest, total = {}, 0
    for bid, files in sorted(groups.items()):
        files = sorted(set(files), key=page_no)
        out_dir = os.path.join(dst, "books", bid, "hi")
        os.makedirs(out_dir, exist_ok=True)
        for i, f in enumerate(files, 1):
            ext = os.path.splitext(f)[1].lower().replace(".jpeg", ".jpg")
            shutil.copyfile(f, os.path.join(out_dir, "%03d%s" % (i, ext)))
        manifest[bid] = {"pages": len(files), "dir": "books/%s/hi" % bid}
        total += len(files)
        print("%-14s %3d 页" % (bid, len(files)))
    with open(os.path.join(dst, "books", "manifest.json"), "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=1)
    print("完成：%d 册 / %d 页 → %s" % (len(manifest), total, dst))

if __name__ == "__main__":
    main()
