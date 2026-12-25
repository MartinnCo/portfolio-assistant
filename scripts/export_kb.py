"""Writes kb/source/*.md from the site's src/content/. kb/source/extra/ is left alone."""

import argparse
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "Portfolio Website"
OUT = ROOT / "kb" / "source"


def plain(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\*\*|`", "", text)
    text = re.sub(r"^\s*- \[x\] ", "Done: ", text, flags=re.M)
    text = re.sub(r"^\s*- \[ \] ", "Planned: ", text, flags=re.M)
    text = re.sub(r"^\s*(?:-|\d+\.) ", "", text, flags=re.M)
    return re.sub(r"^### (?:\d+\. )?(.+)$", r"\1.", text, flags=re.M)


def write(
    name: str, title: str, url: str, body: str, anchors: bool = False, about: str = ""
) -> None:
    flag = ("anchors: yes\n" if anchors else "") + (f"about: {about}\n" if about else "")
    text = f"---\ntitle: {title}\nurl: {url}\n{flag}---\n\n{body.strip()}\n"
    (OUT / name).write_text(text, "utf-8", newline="\n")


def read(path: Path) -> tuple[dict, str]:
    head, body = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text("utf-8"), re.S).groups()
    return yaml.safe_load(head), body.strip()


def sentence(label: str, value) -> str:
    return f"{label}: {str(value).rstrip('.')}." if value else ""


def export_entry(path: Path, kind: str) -> None:
    data, body = read(path)
    # Same rule as hasDetailPage on the site: these have no page of their own.
    has_page = not (data.get("status") == "In progress" and data.get("repo") and not data.get("gallery"))
    url = f"/{kind}/{path.stem}" if has_page else "/#projects"
    overview = [
        data["summary"],
        sentence("Role", data.get("role")),
        sentence("Organisation", data.get("client")),
        sentence("Period", data["period"]),
        sentence("Context", data.get("context")),
        sentence("Status", ". ".join(filter(None, [data.get("status"), data.get("stage")]))),
        sentence("Tools", ", ".join(data["stack"])),
        sentence("Code", data.get("repo")),
    ]
    parts = ["## Overview\n" + "\n".join(filter(None, overview))]
    # Pure link lists and cross-links answer nothing.
    body = re.sub(r"^## (?:Further reading|Related project)\n.*?(?=^## |\Z)", "", body, flags=re.S | re.M)
    if not body.startswith("## "):
        intro, _, rest = body.partition("\n## ")
        parts[0] += "\n" + plain(intro)
        body = "## " + rest if rest else ""
    parts.append(plain(body))
    if results := data.get("results"):
        stats = "; ".join(f"{s['label']}: {s['value']}" for s in results["stats"])
        lines = [*results["points"], f"{results['statsTitle']} {stats}.", results["note"]]
        parts.append(f"## {results.get('heading', 'Results')}\n" + "\n".join(lines))
    write(f"{kind}-{path.stem}.md", data["title"], url, "\n\n".join(parts), has_page, data.get("client", ""))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=SITE, help="Portfolio Website folder")
    content = parser.parse_args().site / "src" / "content"
    for old in OUT.glob("*.md"):
        old.unlink()
    for kind in ("experience", "projects"):
        for path in sorted((content / kind).glob("*.md")):
            export_entry(path, kind)

    profile = yaml.safe_load((content / "site" / "profile.yaml").read_text("utf-8"))[0]
    learning = [read(p)[0]["oneLine"] for p in sorted((content / "learning").glob("*.md"))]
    about = profile["about"]
    write(
        "about.md",
        "About Huy",
        "/#about",
        f"## Background\n{profile['intro']}\n{about['bio']}\n\n## Learning\n" + "\n".join(learning),
    )
    certs = yaml.safe_load(
        (content / "certifications" / "certifications.yaml").read_text("utf-8")
    )
    lines = [f"{c['name']}, {c['issuer']}{', ' + str(c['year']) if c.get('year') else ''}." for c in certs]
    write("certifications.md", "Certifications", "/#certifications", "## Certifications\n" + "\n".join(lines))
    print(f"{len(list(OUT.glob('*.md')))} files written")


if __name__ == "__main__":
    main()
