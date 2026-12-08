# CHI MIN — Interactive Portfolio

Static site: open `index.html`. Rendering uses Preact (vendored in `vendor/`); all images are in `assets/`.

## Journal (blog)

Live at `/blog/` (white, LinkedIn-style article layout). The notebook overlay on the desk has a **JOURNAL →** button that opens it.

### 發一篇新文章

1. 在 GitHub 打開 `posts/` 資料夾 → **Add file → Create new file**。
2. 檔名用 `YYYY-MM-DD-英文短名.md`，例如 `2026-12-15-three-mentors.md`。
3. 開頭貼上這段，再寫內文：

```
---
title: 文章標題
slug: three-mentors
date: 2026-12-15
issue: 第 2 期
tags: 職涯, 英業達
summary: 列表上顯示的一兩句摘要。
source: https://www.linkedin.com/pulse/...   (LinkedIn 原文網址，可省略)
source_label: LinkedIn 電子報
---

## 小標

內文段落……
```

4. 按 **Commit changes**。GitHub Actions 會自動產生 `blog/` 裡的頁面，約 1–2 分鐘後上線。

內文支援：`## 小標`、`- 清單`、`1. 編號清單`、`> 引言`、`**粗體**`、`[連結](網址)`、`![圖片](網址)`，以及長條圖：

````
```bars 圖表標題
項目 A | 47
項目 B | 13
```
````

封面圖：在開頭加 `cover: img/檔名.jpg`（圖片放在 `blog/img/`）。內文插圖：單獨一行寫 `![圖片說明](img/檔名.jpg)`。

想暫時不公開，在開頭加 `draft: true`。本機重建：`python3 scripts/build_blog.py`。

### 關鍵字 icon

建議只在小標前加一個 icon：寫 `## :chart: 數據觀察` 就會顯示粉紅色線條 icon。

可用：`target users chip code gear briefcase cap book wrench chart lightbulb info globe route sparkles pin calendar clock link hash pen check language`
