#!/usr/bin/env python
"""把截图/附件传到 assets 仓库，打印可直接贴进 GitHub 的 markdown。

用法:
    python upload.py <项目> <场景> <文件...>
    python upload.py --private <项目> <场景> <文件...>
    python upload.py --crop 560,90 cc-switch pr-6332 shot1.png shot2.png

例:
    python upload.py cc-switch pr-6332 a.png b.png
    python upload.py --private ie12 report-0825 draft.pdf chart.png

目录结构是 <项目>/<场景>/<文件名>，场景按来源命名（pr-6332、docs、report-0825），
同一件事的图片和附件放在一起，不按文件类型再分一层。

公开仓库打印 raw 绝对链接，可直接贴进任何 GitHub 评论；
私有仓库打印仓库内相对路径，只在该仓库自己的 README/issue 里能渲染。
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PUBLIC_REPO = Path(r"d:/BenHaijing/colab-win/prog/assets")
PRIVATE_REPO = Path(r"d:/BenHaijing/colab-win/prog/assets-private")
PUBLIC_RAW = "https://raw.githubusercontent.com/bigben446/assets/main"

# push 必须用 noreply 邮箱，否则被 GitHub 的邮箱隐私设置拒绝
GIT_IDENT = [
    "-c",
    "user.email=bigben446@users.noreply.github.com",
    "-c",
    "user.name=bigben446",
]


def run(repo: Path, *args, check=True):
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        sys.exit(f"git {' '.join(args)} 失败:\n{result.stdout}{result.stderr}")
    return result


def crop_image(path: Path, left: int, top: int):
    try:
        from PIL import Image
    except ImportError:
        sys.exit("--crop 需要 Pillow：pip install Pillow")
    im = Image.open(path)
    w, h = im.size
    if left >= w or top >= h:
        sys.exit(f"裁剪参数超出图片尺寸 {w}x{h}: {left},{top}")
    im.crop((left, top, w, h)).save(path)


def main():
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--private", action="store_true", help="传到私有仓库")
    parser.add_argument(
        "--crop",
        metavar="LEFT,TOP",
        help="按左上角偏移裁剪（截图去掉侧边栏用），如 560,90",
    )
    parser.add_argument("project", help="项目名，如 cc-switch")
    parser.add_argument("scene", help="场景名，如 pr-6332 / docs / report-0825")
    parser.add_argument("files", nargs="+", help="要上传的文件")
    args = parser.parse_args()

    repo = PRIVATE_REPO if args.private else PUBLIC_REPO
    if not (repo / ".git").is_dir():
        sys.exit(f"assets 仓库不在 {repo}，先 clone 一份")

    sources = [Path(f).expanduser().resolve() for f in args.files]
    missing = [str(s) for s in sources if not s.is_file()]
    if missing:
        sys.exit("文件不存在: " + ", ".join(missing))

    crop = None
    if args.crop:
        try:
            left, top = (int(v) for v in args.crop.split(","))
        except ValueError:
            sys.exit("--crop 格式应为 LEFT,TOP，如 560,90")
        crop = (left, top)

    # 先同步，避免多台机器之间冲突
    run(repo, "pull", "--rebase", "--quiet")

    target_dir = repo / args.project / args.scene
    target_dir.mkdir(parents=True, exist_ok=True)

    copied = []
    for src in sources:
        dst = target_dir / src.name
        if dst.exists():
            print(f"覆盖已有文件: {args.project}/{args.scene}/{src.name}")
        shutil.copyfile(src, dst)
        if crop and dst.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            crop_image(dst, *crop)
        copied.append(dst)

    run(repo, "add", "--", str(target_dir.relative_to(repo)).replace("\\", "/"))
    status = run(repo, "status", "--porcelain")
    if not status.stdout.strip():
        print("内容无变化，跳过提交")
    else:
        run(
            repo,
            *GIT_IDENT,
            "commit",
            "--quiet",
            "-m",
            f"add: {args.project}/{args.scene} ({len(copied)} 个文件)",
        )
        run(repo, "push", "--quiet", "origin", "HEAD")

    print()
    for dst in copied:
        rel = dst.relative_to(repo).as_posix()
        alt = dst.stem
        if args.private:
            print(f"![{alt}]({rel})")
        else:
            print(f"![{alt}]({PUBLIC_RAW}/{rel})")

    if args.private:
        print()
        print("私有仓库的相对路径只在本仓库的 README/issue 里能渲染；")
        print(f"本地副本: {target_dir}")


if __name__ == "__main__":
    main()
