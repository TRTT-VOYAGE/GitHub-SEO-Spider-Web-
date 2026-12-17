"""Idempotently maintain a managed Spider Web block in a local README."""
import argparse
import re
from pathlib import Path

START = "<!-- TRTT-SPIDER-WEB:START -->"
END = "<!-- TRTT-SPIDER-WEB:END -->"
VALID_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def connection_block(repository, role=""):
    if not VALID_REPO.fullmatch(repository):
        raise ValueError("repository must be an exact OWNER/REPOSITORY identifier")
    lines = [START, "## Public Spider Web Connection",
        f"- **Repository:** [{repository}](https://github.com/{repository})",
        "- **Spider Web directory:** https://github.com/TRTT-VOYAGE/GitHub-SEO-Spider-Web-",
        "- **Public registry:** https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json"]
    if role.strip():
        lines.append(f"- **Project role:** {role.strip()}")
    lines += ["- **Relationship:** public discovery/navigation unless a separately verified technical integration is documented.",
        "- **Build status:** README presence does not prove GitHub Pages is enabled, deployed, or live.", END]
    return "\n".join(lines)


def update_readme(content, repository, role=""):
    block = connection_block(repository, role)
    starts, ends = content.count(START), content.count(END)
    if starts == 0 and ends == 0:
        sep = "" if not content else ("\n" if content.endswith("\n") else "\n\n")
        return content + sep + block + "\n", True
    if starts != 1 or ends != 1:
        raise ValueError("README has missing or duplicate Spider Web block markers; refusing ambiguous edit")
    start, end = content.index(START), content.index(END)
    if end < start:
        raise ValueError("README Spider Web markers are out of order")
    updated = content[:start] + block + content[end + len(END):]
    return updated, updated != content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme", type=Path)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--role", default="")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    original = args.readme.read_text(encoding="utf-8")
    updated, changed = update_readme(original, args.repo, args.role)
    if args.check:
        print("UPDATE REQUIRED" if changed else "PASS: README connection block is current")
        return 1 if changed else 0
    if changed:
        args.readme.write_text(updated, encoding="utf-8")
        print("UPDATED: only the managed Spider Web block changed")
    else:
        print("NO CHANGE: connection block is already current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
