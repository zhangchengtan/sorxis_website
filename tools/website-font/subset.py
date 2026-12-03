"""改了官网文案后，重新生成宋体子集。

用法（在仓库根目录下运行）：
    python tools/website-font/subset.py

只收录页面里出现的字，生成的字体文件约 200KB。
字体是思源宋体 Black（Noto Serif SC），SIL OFL 许可，可以商用。
字体原文件约 11MB，不放进仓库；本地没有时会自动下载到本目录。
需要：pip install fonttools brotli
"""
import pathlib
import re
import subprocess
import sys
import urllib.request

here = pathlib.Path(__file__).resolve().parent
site = here.parents[1]  # 仓库根目录 = 网站根目录
SOURCE = here / "NotoSerifSC-Black.otf"
SOURCE_URL = "https://cdn.jsdelivr.net/gh/notofonts/noto-cjk@main/Serif/SubsetOTF/SC/NotoSerifSC-Black.otf"

if not SOURCE.exists():
    print("本地没有字体原文件，正在下载……")
    urllib.request.urlretrieve(SOURCE_URL, SOURCE)

text = ""
for page in sorted(site.rglob("*.html")):  # 首页、corpbuddy/ 等所有页面
    if "tools" in page.relative_to(site).parts:
        continue
    html = page.read_text(encoding="utf-8")
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
    text += re.sub(r"<[^>]+>", " ", html)
text += (site / "assets/js/site.js").read_text(encoding="utf-8")
chars = {c for c in text if not c.isspace()} | set("0123456789:：，。、！？「」（）《》· ")

chars_file = here / "chars.txt"
chars_file.write_text("".join(sorted(chars)), encoding="utf-8")
subprocess.run(
    [
        sys.executable, "-m", "fontTools.subset",
        str(SOURCE),
        f"--text-file={chars_file}",
        "--flavor=woff2",
        "--layout-features=*",
        f"--output-file={site / 'assets/fonts/NotoSerifSC-Black.subset.woff2'}",
    ],
    check=True,
)
print(f"已生成，收录 {len(chars)} 个字")
