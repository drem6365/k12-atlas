# K12 学科知识图谱 · 3D 实验台（单文件网页）

一个可直接双击打开、也可部署成静态站点的教学工具。全部内容内联在 `K12小初高.html` 一个文件里，不依赖任何外链脚本、接口或密钥。

**线上版**：<https://drem6365.github.io/k12-atlas/> ｜ 仓库：<https://github.com/drem6365/k12-atlas>（也发布在豆包：<https://lcnpbnju90i1.doubao.link/app/app_17kwvhcg83w>）

## 现在有什么

| 模块 | 内容 |
| --- | --- |
| 知识图谱 | 4412 个知识点，覆盖 12 个学科（数学 883、语文 827、英语 791、科学 404、物理 269、道德与法治 269、历史 254、生物 201、地理 178、政治 153、化学 147、AI 素养 36） |
| 教材目录 | 人教版 33 册、717 节，其中 701 节已对上图谱知识点（化学 126/127、物理 217/218、数学 124/124、英语 117/126、地理 117/122） |
| 课本页 | 按页看图（双指/滚轮放大到 600%，拖动平移），每页列出该页知识点与相关 3D 实验，可反向跳转 |
| 3D 实验台 | 33 门课，三区工作台（反应区/支撑区/试剂区），器材按课本同步，计算屏给「取值→公式→代入→答案」，考法屏给易错、考点与 4 道随堂题 |
| 必考实验台 | 选择 24 分 + 摆放 16 分 + 操作 60 分，≥80 通关 |
| 听写朗读 | 英语 1489 词；语文按 12 册识字表 3008 字、7384 组词；声母 23、韵母 24 |

## 课本页图怎么来

课本页图不在网页里，而是运行时从同目录的 `books/<册号>/hi/<三位页码>.jpg` 读取，例如 `books/huaxue-9s/hi/049.jpg`。

- 把 `books` 文件夹放在 `K12小初高.html` 同目录，课本页立刻可看、可放大。
- 没有 `books` 文件夹时，课本页仍会显示该页的知识点与相关 3D 实验，图区改为「在人教官网读这一册」的入口。
- **`books/` 不入 Git 仓库**（教材扫描页版权归人教社，仅本地个人教学使用）；当前本地已有 26 册 620 页，清单见 `_tools/pep_need_pages.json`，抓取脚本 `_tools/fetch_pep_pages.py`。

册号：`huaxue-9s / huaxue-9x / huaxue-hs1 / huaxue-hs2 / huaxue-hsx1 / huaxue-hsx2 / huaxue-hsx3`、`wuli-8s / wuli-8x / wuli-9 / wuli-hs1 / wuli-hs2 / wuli-hs3 / wuli-hsx1 / wuli-hsx2 / wuli-hsx3`、`shuxue-7s … shuxue-9s`、`yingyu-7s … yingyu-9s`、`dili-7s … dili-xb2`。

## 一键整理页图

```bash
python3 _tools/pack_books.py <离线包或图片源目录> .
# 输出 books/<册号>/hi/001.jpg 与 books/manifest.json
```

## 本地打开

双击 `K12小初高.html` 即可。若要读课本页图，建议起一个本地静态服务，避免 `file://` 下的路径限制：

```bash
python3 -m http.server 8000
# 浏览器打开 http://localhost:8000/K12小初高.html
```

## 发布

- GitHub Pages（主）：<https://drem6365.github.io/k12-atlas/>，推 `master` 由 `.github/workflows/pages.yml` 自动构建 `K12小初高.html` 为首页
- 豆包应用：`app_17kwvhcg83w`，线上 <https://lcnpbnju90i1.doubao.link/app/app_17kwvhcg83w>

## 改动约定

- 只维护单文件，不拆外链 js/css，不 fetch 本地 JSON。
- 任何宽度不得横向溢出，手机端 390px 起可用。
- 3D 器材名称与课本保持一致；计算必须给全取值、公式、代入、答案。
- 每门实验课随堂题 3–8 道。

## 目录

```
K12小初高.html                     成品（唯一交付物）
活页素材库.md / .json              9 份活页课本的 219 张交互场景拆解（探究题、分步、器材、结论）
完善清单.md                        逐条推进的完善任务表
实验操作规范_分步动画规则_v0.1.md   分步动画与操作判定规范
_tools/pack_books.py               页图整理工具（压缩包/目录 → books/ 结构）
_tools/fetch_pep_pages.py          人教电子课本按需抓页（large→mobile 回退、断点续跑）
_tools/pep_need_pages.json         620 页按需清单
_tools/pep_books.json              33 册册号 → 人教书号
_qa/sh.py                          Playwright 截图自检脚本
.github/workflows/pages.yml        GitHub Pages 自动发布
```
