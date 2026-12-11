# TRTT Voyage — Next 10 Project Repository Plan

**Status:** Proposed through an Owner-review Pull Request. Repositories are not created until the Owner merges the workflow PR and the resulting Actions run succeeds.

## Naming and Google Search approach

Names use the `trtt-` brand prefix plus a clear description of the project's actual function. The word `github` is used only for the repository whose product is specifically GitHub/GitOps automation. Adding the word `github` to unrelated repository names would make them less accurate and would not create a Google ranking advantage.

Google's guidance favors descriptive, readable URLs and useful, people-first content. A repository name alone cannot guarantee indexing, ranking, traffic, or a search result. Each project must eventually publish original, useful documentation, crawlable pages, accurate titles, and links that explain its role.

References:
- Google URL structure: https://developers.google.com/search/docs/crawling-indexing/url-structure
- Google SEO Starter Guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
- Google Search Essentials: https://developers.google.com/search/docs/essentials

## Proposed repositories

| # | Repository | Responsibility | Related TRTT projects |
|---:|---|---|---|
| 1 | [trtt-seo-technical-audit-engine](https://github.com/TRTT-VOYAGE/trtt-seo-technical-audit-engine) | Authorized technical SEO crawl and audit reports | GitHub-SEO-Spider-Web-, trtt-ai-web-crawler-data-extractor |
| 2 | [trtt-google-search-console-insights](https://github.com/TRTT-VOYAGE/trtt-google-search-console-insights) | Search Console queries, pages, clicks, impressions and CTR insights | TRTTVOYAGE, GitHub-SEO-Spider-Web- |
| 3 | [trtt-website-sitemap-robots-manager](https://github.com/TRTT-VOYAGE/trtt-website-sitemap-robots-manager) | XML sitemap generation and robots.txt validation | GitHub-SEO-Spider-Web-, trtt-ai-web-crawler-data-extractor |
| 4 | [trtt-schema-markup-generator](https://github.com/TRTT-VOYAGE/trtt-schema-markup-generator) | Accurate Schema.org and JSON-LD tooling | TRTT-Voyage-Publishing-Website, GitHub-SEO-Spider-Web- |
| 5 | [trtt-headless-content-publishing-pipeline](https://github.com/TRTT-VOYAGE/trtt-headless-content-publishing-pipeline) | Governed editorial automation and publishing hand-offs | TRTT-Voyage-Publishing-Website, DR-DK-SOVEREIGN-AI-OS |
| 6 | [trtt-blogger-publishing-automation](https://github.com/TRTT-VOYAGE/trtt-blogger-publishing-automation) | Blogger API drafts, metadata, labels and approved publishing | TRTTVOYAGE, TRTT-Voyage-Publishing-Website |
| 7 | [trtt-travel-affiliate-link-manager](https://github.com/TRTT-VOYAGE/trtt-travel-affiliate-link-manager) | Travel affiliate link registry, disclosures and click reporting | TRTTVOYAGE, TRTT-Voyage-Publishing-Website |
| 8 | [trtt-erp-crm-business-platform](https://github.com/TRTT-VOYAGE/trtt-erp-crm-business-platform) | Modular ERP/CRM business workflows | DR-DK-SAAS-NEW, DR-DK-SOVEREIGN-AI-OS |
| 9 | [trtt-telegram-bot-miniapp-platform](https://github.com/TRTT-VOYAGE/trtt-telegram-bot-miniapp-platform) | Telegram bots and Mini Apps for approved workflows | DR-DK-SOVEREIGN-AI-OS, TRTTVOYAGE |
| 10 | [trtt-github-gitops-pr-governance](https://github.com/TRTT-VOYAGE/trtt-github-gitops-pr-governance) | GitHub Actions, GitOps, PR checks and human approval gates | GitHub-SEO-Spider-Web-, DR-DK-SOVEREIGN-AI-OS, TheRules |

## Shared repository standard

Every created repository will start with:
- A project-specific README describing purpose and boundaries.
- Links to the TRTT Voyage GitHub organization, this Spider Web directory, TheRules, and relevant sibling projects.
- Plain-language discovery terms that accurately describe the actual purpose (no keyword stuffing).
- An explicit implementation status: workspace created; code, integrations, tests, security review, deployment and production readiness not yet verified.
- A provenance statement: original TRTT workspace; no third-party source code imported.
- A reminder to review licenses, attribution, privacy, security and API terms before adding external dependencies or integrations.

The workflow is limited to the ten exact repository names in its allowlist. It creates public repositories only, skips an existing public repository, and fails safely if a same-named repository exists privately or under a different owner. It does not rename, delete, modify, or import code into existing Fork repositories.

## Owner approval and execution

1. Review the ten names and responsibilities in this document.
2. Review the workflow diff and its fixed allowlist.
3. Owner merges the Pull Request.
4. The push-triggered GitHub Actions workflow verifies the token identity as `TRTT-VOYAGE`, creates the ten public repositories, initializes their READMEs, and checks ownership/visibility.
5. Verify the run logs and read back all ten README files before reporting success.

**No repository creation is claimed before step 5.**

**Owner:** Abu Taher · TRTT-VOYAGE  
**Copyright:** © 2027 TRTT VOYAGE. Third-party materials remain subject to their own terms.
