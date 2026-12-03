"""把官网打成发布包，输出到 tools/deploy/out/。

只打网站本身的文件（页面和 assets）；仓库里的 tools/、README、git 相关文件不会进发布包，
不会被传到服务器上。
"""
import pathlib
import tarfile
import time

site = pathlib.Path(__file__).resolve().parents[2]  # 仓库根目录 = 网站根目录
out_dir = pathlib.Path(__file__).resolve().parent / "out"
out_dir.mkdir(exist_ok=True)

SKIP_TOP = {"tools", "README.md"}  # 根目录下不发布的


def publishable(p: pathlib.Path) -> bool:
    rel = p.relative_to(site)
    if rel.parts[0] in SKIP_TOP:
        return False
    return not any(part.startswith(".") for part in rel.parts)  # .git、.gitignore 等


ts = time.strftime("%Y%m%d-%H%M%S")
out = out_dir / f"site-{ts}.tar.gz"
n = 0
with tarfile.open(out, "w:gz") as t:
    for p in sorted(site.rglob("*")):
        if p.is_file() and publishable(p):
            t.add(p, arcname=p.relative_to(site).as_posix())
            n += 1
print(f"{out.name} {n} files {out.stat().st_size / 1e6:.1f} MB")
print(ts)
