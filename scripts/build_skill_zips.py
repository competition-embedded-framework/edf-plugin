"""Build one standalone ZIP per skill, for apps that take skills one by one (claude.ai upload,
ChatGPT skills).

Inside the plugin, skills reach the shared templates and profiles at ../../templates/ and
../../profiles/. A skill uploaded alone has no such folders, so each ZIP carries its own copy
under assets/ and the paths in its Markdown files are rewritten to match:

    <skill>/SKILL.md, references/...      (from skills/<skill>/)
    <skill>/assets/templates/...          (copy of templates/)
    <skill>/assets/profiles/...           (copy of profiles/)
    <skill>/assets/references/...         (other skills' reference files, e.g. framework-base.md)

The skill folder sits at the top of the ZIP, as the upload requires.

    python scripts/build_skill_zips.py [--out dist/skills]
"""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ("templates", "profiles")

# ../../templates/x -> assets/templates/x ; `templates/x -> `assets/templates/x (paths given
# from the plugin root). A bare "profiles/ folder" in prose is left alone.
REWRITES = [
    (re.compile(r"(?:\.\./)+(templates|profiles)/"), r"assets/\1/"),
    (re.compile(r"`(templates)/"), r"`assets/\1/"),
    # another skill's reference file -> the copy under assets/references/
    (re.compile(r"\.\./[\w-]+/references/"), "assets/references/"),
    # another skill's SKILL.md -> its name (it is uploaded as a separate skill)
    (re.compile(r"\.\./([\w-]+)/SKILL\.md"), r"\1"),
]


def rewrite(text: str) -> str:
    for pattern, repl in REWRITES:
        text = pattern.sub(repl, text)
    return text


def build(skill: Path, out: Path) -> Path:
    name = skill.name
    target = out / f"{name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill.rglob("*")):
            if not f.is_file():
                continue
            arc = f"{name}/{f.relative_to(skill).as_posix()}"
            if f.suffix == ".md":
                z.writestr(arc, rewrite(f.read_text(encoding="utf-8")))
            else:
                z.write(f, arc)
        for ref in sorted((ROOT / "skills").glob("*/references/*.md")):
            if ref.parent.parent != skill:
                z.writestr(f"{name}/assets/references/{ref.name}", rewrite(ref.read_text(encoding="utf-8")))
        for folder in SHARED:
            for f in sorted((ROOT / folder).rglob("*")):
                if f.is_file():
                    z.write(f, f"{name}/assets/{folder}/{f.relative_to(ROOT / folder).as_posix()}")
    return target


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "dist" / "skills"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    for skill in sorted(p for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()):
        z = build(skill, out)
        print(f"{z.relative_to(out.parent) if out.parent in z.parents else z}  {z.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
