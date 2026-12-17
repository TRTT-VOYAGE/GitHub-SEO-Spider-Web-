"""Read-only public repository audit for README and GitHub Pages readiness."""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.github.com"
CALLER = ".github/workflows/trtt-spider-pages.yml"
START = "<!-- TRTT-SPIDER-WEB:START -->"
END = "<!-- TRTT-SPIDER-WEB:END -->"


class GitHubAPIError(RuntimeError):
    pass


def api_get(path, token=""):
    url = path if path.startswith("https://") else API + path
    headers = {"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"TRTT-Spider-Web-ReadOnly-Audit"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        if exc.code in (401,403):
            return {"_error":exc.code}
        raise GitHubAPIError(f"GitHub API GET failed ({exc.code}) for {url}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise GitHubAPIError(f"GitHub API GET failed for {url}: {exc}") from exc


def list_public_repositories(owner, token="", get_json=None):
    """List only public repositories owned by a GitHub user or organization.

    GitHub exposes separate list endpoints for users and organizations. Detect
    the owner type first; never fall back to an unscoped repository search.
    """
    getter = get_json or (lambda path: api_get(path, token))
    encoded_owner = urllib.parse.quote(owner, safe="")
    profile = getter(f"/users/{encoded_owner}")
    if not isinstance(profile, dict) or profile.get("_error") or profile.get("type") not in ("User", "Organization"):
        raise GitHubAPIError(f"GitHub owner profile unavailable or unsupported for {owner}")

    owner_type = profile["type"]
    rows, page = [], 1
    while True:
        if owner_type == "Organization":
            path = (
                f"/orgs/{encoded_owner}/repos?type=public&sort=full_name"
                f"&direction=asc&per_page=100&page={page}"
            )
        else:
            path = (
                f"/users/{encoded_owner}/repos?type=owner&visibility=public"
                f"&sort=full_name&direction=asc&per_page=100&page={page}"
            )
        result = getter(path)
        if not isinstance(result, list):
            raise GitHubAPIError(f"Public repository listing unavailable for {owner}")
        rows.extend(
            repository for repository in result
            if isinstance(repository, dict) and repository.get("private") is False
        )
        if len(result) < 100:
            break
        page += 1
    return sorted(rows, key=lambda repository: repository.get("full_name", "").casefold())


def _optional(path, token):
    return api_get(path, token)


def audit_repository(repo, token="", get_json=None):
    getter = get_json or (lambda path: api_get(path, token))
    full = repo.get("full_name","")
    branch = urllib.parse.quote(repo.get("default_branch") or "main", safe="")
    readme = getter(f"/repos/{full}/readme?ref={branch}")
    if readme is None:
        readme_status = "MISSING"
    elif readme.get("_error"):
        readme_status = "NOT_VERIFIED"
    else:
        try:
            content = base64.b64decode(readme.get("content","")).decode("utf-8", errors="replace")
        except (ValueError, TypeError):
            content = ""
        a, b = content.count(START), content.count(END)
        if a == 1 and b == 1 and content.index(START) < content.index(END):
            readme_status = "CONNECTED_BLOCK_PRESENT"
        elif a == 0 and b == 0:
            readme_status = "BLOCK_NOT_PRESENT"
        else:
            readme_status = "AMBIGUOUS_MARKERS"

    caller = getter(f"/repos/{full}/contents/{CALLER}?ref={branch}")
    caller_status = "NOT_INSTALLED" if caller is None else ("NOT_VERIFIED" if caller.get("_error") else "PRESENT")

    if repo.get("has_pages") is not True:
        pages_status, pages_url, build_type = "NOT_ENABLED", None, None
    else:
        pages = getter(f"/repos/{full}/pages")
        if pages is None:
            pages_status, pages_url, build_type = "CONFIG_NOT_FOUND", None, None
        elif pages.get("_error"):
            pages_status, pages_url, build_type = "NOT_VERIFIED", None, None
        else:
            pages_url, build_type = pages.get("html_url"), pages.get("build_type")
            pages_status = "CONFIGURED" if pages_url else "NOT_VERIFIED"

    return {"repository":full,"default_branch":repo.get("default_branch") or "main",
        "archived":bool(repo.get("archived",False)),"fork":bool(repo.get("fork",False)),
        "readme_status":readme_status,"pages_enabled_in_repo_metadata":repo.get("has_pages") is True,
        "pages_configuration_status":pages_status,"pages_url":pages_url,
        "pages_build_type":build_type,"caller_workflow_status":caller_status}


def summarize(rows):
    return {
        "public_repositories_audited":len(rows),
        "readme_connected_block_present":sum(r["readme_status"]=="CONNECTED_BLOCK_PRESENT" for r in rows),
        "readme_block_not_present":sum(r["readme_status"]=="BLOCK_NOT_PRESENT" for r in rows),
        "readme_missing":sum(r["readme_status"]=="MISSING" for r in rows),
        "readme_not_verified_or_ambiguous":sum(r["readme_status"] in ("NOT_VERIFIED","AMBIGUOUS_MARKERS") for r in rows),
        "pages_configured":sum(r["pages_configuration_status"]=="CONFIGURED" for r in rows),
        "pages_not_enabled":sum(r["pages_configuration_status"]=="NOT_ENABLED" for r in rows),
        "pages_not_verified_or_missing":sum(r["pages_configuration_status"] in ("NOT_VERIFIED","CONFIG_NOT_FOUND") for r in rows),
        "pages_caller_workflow_present":sum(r["caller_workflow_status"]=="PRESENT" for r in rows)}


def markdown_report(owner, observed, summary, rows):
    lines=[f"# Public repository readiness audit — {owner}","",f"- **Observed at (UTC):** {observed}",
        "- **Scope:** public repositories only; private repositories are excluded.",
        "- **Mode:** read-only GitHub REST GET requests; no repository writes or settings changes.",
        "- **Important:** Pages API configuration is not a live HTTP availability check or deployment proof.","","## Summary",""]
    lines += [f"- **{k.replace('_',' ')}:** {v}" for k,v in summary.items()]
    lines += ["","## Repository results","","| Repository | README | Pages config | Pages caller | Archived |","|---|---|---|---|---:|"]
    for r in rows:
        lines.append(f"| [{r['repository']}](https://github.com/{r['repository']}) | {r['readme_status']} | {r['pages_configuration_status']} | {r['caller_workflow_status']} | {'yes' if r['archived'] else 'no'} |")
    lines += ["","## Boundaries","",
        "- Private repositories and private source are excluded.",
        "- README marker presence is not a code audit or proof of a technical integration.",
        "- Pages configuration does not prove a successful build, deployment, DNS, or live response.",
        "- Each target repo needs an Owner-reviewed caller workflow and Pages configuration.",
        "- This audit performs no README commits, branch creation, PR creation, or deployment.",""]
    return "\n".join(lines)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner",default="TRTT-VOYAGE")
    parser.add_argument("--json-out",default="repository-fleet-audit.json")
    parser.add_argument("--markdown-out",default="repository-fleet-audit.md")
    args=parser.parse_args()
    token=os.environ.get("GITHUB_TOKEN","")
    try:
        repos=list_public_repositories(args.owner,token)
        rows=[audit_repository(repo,token) for repo in repos]
    except GitHubAPIError as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2
    observed=datetime.now(timezone.utc).isoformat(timespec="seconds")
    summary=summarize(rows)
    report={"schema_version":1,"owner":args.owner,"observed_at_utc":observed,
        "scope":"public_repositories_only","mode":"read_only","summary":summary,"repositories":rows}
    Path(args.json_out).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    Path(args.markdown_out).write_text(markdown_report(args.owner,observed,summary,rows),encoding="utf-8")
    print(json.dumps(summary,indent=2,sort_keys=True))
    print("PASS: read-only audit reports written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
