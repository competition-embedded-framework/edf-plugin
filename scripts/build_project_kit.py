"""Build the Project kit: the framework as a few knowledge files plus instructions, for assistants
without skills or MCP (Claude Projects on the free plan, a custom GPT, any chat that takes files).

    dist/project-kit/
      INSTRUCTIONS.md                 paste into the project's custom instructions
      1-edf-framework.md              edf-start + framework base
      2-edf-phases.md                 phase skills 1-7 (+ references) and the phase review
      3-edf-safety-and-profiles.md    safety module, edf-profile and every profile
      4-edf-templates.md              every template, one section per path
      README.md                       how to set it up (EN + PT)
    dist/edf-project-kit.zip

    python scripts/build_project_kit.py
"""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
OUT = ROOT / "dist" / "project-kit"

PHASES = ["edf-phase1-prerequisites", "edf-phase2-architecture", "edf-phase3-hardware-firmware",
          "edf-phase4-software-hmi", "edf-phase5-power", "edf-phase6-validation",
          "edf-phase7-documentation", "edf-phase-review"]

FENCE = {".csv": "csv", ".yaml": "yaml", ".md": "markdown"}


def body(md: str) -> str:
    """Drop YAML frontmatter, fix paths that only make sense inside the plugin."""
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    md = re.sub(r"(?:\.\./)+(templates|profiles)/", r"\1/", md)
    # links and paths to reference files (own or another skill's) -> section titles
    md = re.sub(r"\[([^\]]+)\]\((?:\.\./[\w-]+/)?references/([^)]+)\)",
                lambda m: f'section "Reference: {m[2]}"' if "references/" in m[1]
                else f'{m[1]} (section "Reference: {m[2]}")', md)
    md = re.sub(r"(?:\.\./[\w-]+/)?(?<![(\w])references/([\w.-]+\.md)", r'section "Reference: \1"', md)
    md = re.sub(r"\.\./([\w-]+)/SKILL\.md", r"Skill: \1", md)
    # shift headings one level down so each file keeps a single top level
    return re.sub(r"^(#{1,5}) ", r"#\1 ", md, flags=re.M).strip() + "\n"


def skill_section(name: str) -> str:
    d = SKILLS / name
    parts = [f"# Skill: {name}\n", body((d / "SKILL.md").read_text(encoding="utf-8"))]
    for ref in sorted((d / "references").glob("*.md")):
        parts += [f"\n# Reference: {ref.name} (skill {name})\n", body(ref.read_text(encoding="utf-8"))]
    return "\n".join(parts)


def file_section(path: Path, base: Path) -> str:
    rel = f"{base.name}/{path.relative_to(base).as_posix()}"
    text = path.read_text(encoding="utf-8").rstrip("\n")
    return f"# {rel}\n\n````{FENCE.get(path.suffix, '')}\n{text}\n````\n"


def header(title: str, what: str) -> str:
    return (f"<!-- Embedded Design Framework, Project kit. Generated from "
            f"github.com/competition-embedded-framework/edf-plugin; edit the plugin, not this file. -->\n\n"
            f"**{title}** — {what}\n\n")


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    files = {
        "1-edf-framework.md": header("EDF framework", "rules of every phase and how to start or resume a project.")
        + skill_section("edf-start"),
        "2-edf-phases.md": header("EDF phases", "one section per phase, then the phase review.")
        + "\n".join(skill_section(s) for s in PHASES),
        "3-edf-safety-and-profiles.md": header("Safety module and competition profiles",
                                               "optional safety module, building a profile, example profiles.")
        + skill_section("edf-safety") + "\n" + skill_section("edf-profile") + "\n"
        + "\n".join(file_section(p, ROOT / "profiles") for p in sorted((ROOT / "profiles").glob("*.yaml"))),
        "4-edf-templates.md": header("EDF templates", "copy each one to the path in its title, in the team's repository.")
        + "\n".join(file_section(p, ROOT / "templates")
                    for p in sorted((ROOT / "templates").rglob("*")) if p.is_file()),
    }
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    for name in ("INSTRUCTIONS.md", "README.md"):
        shutil.copy(ROOT / "project-kit" / name, OUT / name)
    archive = OUT.parent / "edf-project-kit.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.iterdir()):
            z.write(f, f"edf-project-kit/{f.name}")
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:32} {f.stat().st_size // 1024:4} KB")
    print(f"{archive.name:32} {archive.stat().st_size // 1024:4} KB")


if __name__ == "__main__":
    main()
