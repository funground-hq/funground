"""Check that every relative link in the Markdown docs points to a file that exists: python tools/check_links.py"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)|<img[^>]*src=\"([^\"]+)\"")


def broken_links():
    for page in sorted(ROOT.glob("**/*.md")):
        if any(part in (".git", "build", "dist", ".venv") for part in page.parts):
            continue
        for match in LINK.finditer(page.read_text(encoding="utf-8")):
            target = match.group(1) or match.group(2)
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue                                     # a web address or a heading on the same page
            path = (page.parent / target.split("#")[0]).resolve()
            if not path.exists():
                yield page.relative_to(ROOT), target


if __name__ == "__main__":
    bad = list(broken_links())
    for page, target in bad:
        print(f"{page}: broken link {target}")
    print(f"{len(bad)} broken links")
    sys.exit(1 if bad else 0)
