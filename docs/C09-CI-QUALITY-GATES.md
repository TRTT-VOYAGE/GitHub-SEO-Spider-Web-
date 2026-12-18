# C-09 — Spider Web CI Quality Gates

**Child workstream:** C-09  
**Parent:** GUP Spider Web Mother Control Plane PR #41 — merged by the Owner  
**Repository:** TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB  
**Execution boundary:** CI validation only; GUP remains PLAN_ONLY.

## Scope

The GUP Spider Web Quality Gates workflow validates the immutable pull-request head commit. It:

- validates every JSON Schema under schemas/ using the schema's declared draft;
- compiles Python source and runs the existing Python and Node test suites;
- scans changed text files for high-confidence GitHub token, AWS access-key and private-key markers;
- checks changed Markdown files for balanced fenced code blocks and existing repository-local link targets;
- runs Bandit against changed Python files at high severity and high confidence;
- checks the exact checked-out commit against the PR head SHA before and after validation.

## Evidence and limits

- A passing workflow proves only that these configured checks passed for the exact commit.
- The credential scan is a high-confidence pattern check, not a complete secret scanner or proof that no sensitive data exists.
- Bandit is static analysis, not a penetration test or complete security audit.
- Markdown checks cover changed Markdown files and inline local links; they do not prove external links are reachable.
- CI does not crawl external websites, call GitHub APIs from GUP, create PRs, write to other repositories, deploy, publish or activate a production runtime.
- No workflow is manually dispatched by this change. The workflow runs only from its configured pull-request event.

**Status:** implementation proposed in this Child PR; workflow results remain NOT TESTED until GitHub reports the run outcome.

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**
