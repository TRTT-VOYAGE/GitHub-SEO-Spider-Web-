# Safe SEO Spider — Read-Only Pilot

**Repository:** \`TRTT-VOYAGE/GitHub-SEO-Spider-Web-\`  
**Role:** bounded public-page inspection for SEO metadata  
**Governance:** [TheRules — Owner-Governed GitOps Pipeline](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/governance/OWNER-GOVERNED-GITOPS-PIPELINE.md)

## Status and boundary

This change introduces a local, opt-in, read-only crawler. It is not a hosted service, scheduled workflow, production crawler, search-ranking system, or automatic SEO repair tool. No crawl is run by CI. The GitHub workflow runs unit tests only.

The crawler:
- Requires explicit start URLs and an explicit hostname allowlist.
- Supports HTTP and HTTPS only; rejects URL credentials, IP-literal hosts and non-standard ports.
- Resolves hosts and rejects non-public IP addresses before each request.
- Checks \`robots.txt\`; a robots server error or unavailable policy fails closed. A standard 404 means no robots file was published.
- Does not follow redirects, submit forms, authenticate, execute JavaScript, or change remote content.
- Uses GET only, a fixed user agent, minimum one-second request spacing, bounded timeouts, response-size caps, maximum 50 pages and maximum depth 3.
- Analyses server-delivered HTML only and emits metadata findings; it does not calculate a ranking score or promise search performance.
- Does not write to GitHub, other repositories, databases, or external services.

The default command is **PLAN_ONLY** and performs no network request. Network activity requires the explicit \`--run\` flag.

## Local usage

Run a plan first:

\`\`\`bash
python -m spider.crawler --start-url https://example.com/ --allow-domain example.com
\`\`\`

Only after confirming that the target is yours to inspect and the allowlist is correct, opt into a bounded crawl:

\`\`\`bash
python -m spider.crawler --start-url https://example.com/ --allow-domain example.com --run --max-pages 20 --max-depth 1 --delay-seconds 1
\`\`\`

Repeat \`--start-url\` and \`--allow-domain\` only for additional explicitly authorized targets. The crawler never expands the allowlist from discovered links.

## Output

The JSON report includes page URL, HTTP status, content type, title presence, meta-description presence, canonical URL presence and H1 count. It stores no page body, cookies, credentials, form data or personal profile data. Treat report output as diagnostic metadata and review it before sharing.

## Known limitations and residual risks

- No browser rendering, JavaScript execution, sitemap discovery, structured-data validation, image analysis or Core Web Vitals measurement.
- Redirects are deliberately not followed; redirected URLs are reported as HTTP errors.
- DNS is checked before requests, but this lightweight tool is not a hardened network sandbox and is not intended for hostile or adversarial domains. Run it in a network environment with outbound access restricted to the approved targets.
- Robots rules are advisory crawl policy, not legal permission. Obtain authorization to inspect each target and comply with applicable terms and law.
- No live external crawl has been performed as part of this pull request.

## Acceptance evidence

- Unit tests use an injected fake transport and do not access the public internet.
- GitHub Actions validates syntax and runs the test suite only.
- Live target authorization, actual crawl output, deployment and production scheduling remain **NOT TESTED / NOT AUTHORIZED** until separately approved by the Owner.
