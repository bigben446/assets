# assets

PR 截图、文档配图与附件的图床。公开可访问，用 raw 链接嵌进任何 GitHub 评论。

不能公开的东西放 [`assets-private`](https://github.com/bigben446/assets-private)，结构和用法完全一样。

## 目录结构

```
<项目>/<场景>/<文件>
```

场景按**来源**命名，不按文件类型分：

```
cc-switch/
├─ pr-6332/
│  ├─ 01-markdown-inline.png
│  └─ 02-collapsed-preview.png
└─ docs/
pymol-gptx/
```

同一件事的截图和附件放在一起。`.png` 和 `.csv` 看扩展名就分得出，不需要目录再分一遍；
找东西时问的是「6332 那个 PR 的图在哪」，不是「图片都在哪」。

## 上传

```bash
python upload.py cc-switch pr-6332 a.png b.png
python upload.py --private ie12 report-0825 draft.pdf chart.png
python upload.py --crop 560,90 cc-switch pr-6332 shot.png
```

脚本会 pull、复制、commit、push，然后打印可以直接贴进评论的 markdown。
`--crop LEFT,TOP` 按左上角偏移裁剪，截图去掉侧边栏用——**发之前务必检查截图里有没有
不该公开的内容**（会话列表、路径、文件名都算）。

本地 clone 位置写死在脚本开头的 `PUBLIC_REPO` / `PRIVATE_REPO`（当前为
`d:/BenHaijing/colab-win/prog/assets` 与 `.../prog/assets-private`），换机器改这两行。

## 链接形式

- **公开**：`https://raw.githubusercontent.com/bigben446/assets/main/<项目>/<场景>/<文件>`
  返回 `Content-Type: image/png`，GitHub 评论里经 camo 代理正常显示。
- **私有**：只能用仓库内**相对路径**（`![x](cc-switch/pr-6332/01.png)`），
  且只在该仓库自己的 README/issue 里渲染。私有仓库的 raw 链接和 release 附件都要带
  token，匿名访问返回 404，不能用于嵌图。

## 为什么不用 Release 附件

Release 附件不进 git 对象库、删了真能释放空间，实测在 GitHub 评论里也能正常显示
（`application/octet-stream` + `Content-Disposition: attachment` 不影响 `<img>`，
最终响应没有 `nosniff`，浏览器会做内容嗅探）。

但 release tag 是扁平的，撑不起「项目 / 场景」两层结构，而且私有仓库的 release 附件
匿名 404、嵌不了图。普通文件能同时满足这两点，代价是仓库只涨不缩——按一张截图
100–200KB、一年几十张算，几 MB 而已。真需要清理时，force push 一个全新的孤儿 commit
覆盖 main 才能真正丢掉旧对象（删文件不减体积）。

## 注意

**这个仓库里的文件被外部评论引用着，删文件会让那些评论里的图裂掉。** 清理前先确认
相关 PR/issue 是否还需要。
