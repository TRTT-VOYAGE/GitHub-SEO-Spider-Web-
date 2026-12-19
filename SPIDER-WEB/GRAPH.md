# Spider Web Dependency Graph — Five-Repository Pilot

**Observed:** 2026-12-19  
**Source:** TheRules `registry/public-spider-web-graph.json` plus current repository README and metadata readback.

```mermaid
flowchart TD
    HUB["Discovery Hub<br/>public discovery directory"]
    OWNER["ABU-TAHER<br/>Founder profile"]
    OS["DR-DK-SOVEREIGN-AI-OS<br/>Factory / governance architecture"]
    CRM["TRTT-CLIENTFLOW<br/>CRM product"]
    WEB["TRTT-Voyage-Publishing-Website<br/>Publishing platform"]

    HUB -. "public_portfolio_listing<br/>dependency = false" .-> OWNER
    HUB -. "public_portfolio_listing<br/>dependency = false" .-> OS
    HUB -. "public_portfolio_listing<br/>dependency = false" .-> CRM
    HUB -. "public_portfolio_listing<br/>dependency = false" .-> WEB
```

## Relationship findings

| From | To | Relationship | Technical dependency? | Evidence |
|---|---|---|---|---|
| Discovery Hub | ABU-TAHER | Public portfolio listing | **No** | TheRules canonical graph |
| Discovery Hub | DR-DK-SOVEREIGN-AI-OS | Public portfolio listing | **No** | TheRules canonical graph |
| Discovery Hub | TRTT-CLIENTFLOW | Public portfolio listing | **No** | TheRules canonical graph |
| Discovery Hub | Publishing Website | Public portfolio listing | **No** | TheRules canonical graph |

**Result:** four directory edges are verified in the canonical public graph. No technical dependency edge among these five repositories is verified. The Website and ClientFlow READMEs explicitly describe their Spider Web relationship as public navigation/discovery and state `technical dependency: false`.

## Important distinction

A repository link, hub role, shared brand, workflow reference or README statement does not prove a package dependency, API call, shared database, deployment coupling or runtime integration. Technical edges must be added only after source-code/configuration evidence identifies the dependency and the evidence is independently checked.

TheRules graph snapshot reports 89 public nodes and 88 directory edges as observed on 2026-12-18. This five-node view is a focused pilot projection, not a replacement for the canonical registry.
