"""Build a static, public-only Spider Web control-view snapshot."""
from __future__ import annotations

from collections.abc import Mapping
from html import escape
import re
from typing import Any

_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_STATUSES = {
    "DISCOVERED", "ASSERTED", "INDEPENDENTLY_VERIFIED",
    "ELIGIBLE", "ONBOARDED", "LIVE_VERIFIED",
}
_MAX_NODES = 1000


class ControlViewError(ValueError):
    """Raised when the supplied public snapshot cannot be rendered safely."""


def build_control_view(
    registry: Mapping[str, Any],
    *,
    graph: Mapping[str, Any] | None = None,
    readiness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine caller-supplied public snapshots into a display-only view model."""
    if not isinstance(registry, Mapping):
        raise ControlViewError("registry must be an object")
    if registry.get("scope") != "public_repositories_only" or registry.get("mode") != "registry_only":
        raise ControlViewError("registry must be public_repositories_only / registry_only")
    governance = registry.get("governance")
    if not isinstance(governance, Mapping) or governance.get("public_scope_only") is not True:
        raise ControlViewError("registry must explicitly declare public_scope_only")
    if governance.get("live_claims_from_configuration") is not False:
        raise ControlViewError("registry must forbid live claims from configuration")
    owner = registry.get("owner")
    if not isinstance(owner, str) or not owner.strip():
        raise ControlViewError("registry owner must be a non-empty string")
    nodes = registry.get("nodes")
    if not isinstance(nodes, list) or not nodes or len(nodes) > _MAX_NODES:
        raise ControlViewError("registry nodes must be a non-empty list of at most 1000 entries")
    summary = registry.get("summary")
    if not isinstance(summary, Mapping) or summary.get("public_repositories_registered") != len(nodes):
        raise ControlViewError("registry summary count must match nodes")

    by_name: dict[str, Mapping[str, Any]] = {}
    for index, node in enumerate(nodes):
        if not isinstance(node, Mapping):
            raise ControlViewError(f"registry nodes[{index}] must be an object")
        name = node.get("repository")
        if not isinstance(name, str) or _REPOSITORY.fullmatch(name) is None:
            raise ControlViewError(f"registry nodes[{index}].repository must be owner/name")
        if name.split("/", 1)[0].casefold() != owner.casefold():
            raise ControlViewError(f"registry nodes[{index}] owner mismatch")
        if name.casefold() in by_name:
            raise ControlViewError(f"duplicate repository: {name}")
        if node.get("visibility") != "public" or node.get("fork_status") != "NOT_FORK":
            raise ControlViewError(f"registry nodes[{index}] is outside the public non-fork lane")
        if not isinstance(node.get("default_branch"), str) or not node["default_branch"].strip():
            raise ControlViewError(f"registry nodes[{index}].default_branch must be non-empty")
        if not isinstance(node.get("archived"), bool):
            raise ControlViewError(f"registry nodes[{index}].archived must be boolean")
        by_name[name.casefold()] = node

    graph_degree: dict[str, int] = {}
    graph_node_count = 0
    edge_count = 0
    if graph is not None:
        if not isinstance(graph, Mapping) or graph.get("public_lane_only") is not True:
            raise ControlViewError("graph must be an explicitly public graph snapshot")
        graph_nodes, graph_edges = graph.get("nodes"), graph.get("edges")
        if not isinstance(graph_nodes, list) or not isinstance(graph_edges, list):
            raise ControlViewError("graph nodes and edges must be lists")
        graph_names: set[str] = set()
        for index, node in enumerate(graph_nodes):
            if not isinstance(node, Mapping) or node.get("visibility") != "PUBLIC":
                raise ControlViewError(f"graph nodes[{index}] must be public objects")
            name = node.get("repository")
            if not isinstance(name, str) or name.casefold() not in by_name:
                raise ControlViewError(f"graph nodes[{index}] is not present in the registry")
            if name.casefold() in graph_names:
                raise ControlViewError(f"duplicate graph node: {name}")
            graph_names.add(name.casefold())
            graph_degree[name.casefold()] = 0
        for index, edge in enumerate(graph_edges):
            if not isinstance(edge, Mapping):
                raise ControlViewError(f"graph edges[{index}] must be an object")
            source, target = edge.get("source"), edge.get("target")
            if not isinstance(source, str) or not isinstance(target, str):
                raise ControlViewError(f"graph edges[{index}] requires source and target")
            if source.casefold() not in graph_names or target.casefold() not in graph_names:
                raise ControlViewError(f"graph edges[{index}] endpoint is not a graph node")
            graph_degree[source.casefold()] += 1
            graph_degree[target.casefold()] += 1
        graph_node_count, edge_count = len(graph_nodes), len(graph_edges)

    readiness_by_name: dict[str, Mapping[str, Any]] = {}
    if readiness is not None:
        if not isinstance(readiness, Mapping) or readiness.get("public_lane_only") is not True:
            raise ControlViewError("readiness must be an explicitly public matrix")
        readiness_rows = readiness.get("repositories")
        if not isinstance(readiness_rows, list):
            raise ControlViewError("readiness.repositories must be a list")
        for index, row in enumerate(readiness_rows):
            if not isinstance(row, Mapping):
                raise ControlViewError(f"readiness.repositories[{index}] must be an object")
            name = row.get("repository")
            if not isinstance(name, str) or name.casefold() not in by_name:
                raise ControlViewError(f"readiness.repositories[{index}] is not present in the registry")
            if name.casefold() in readiness_by_name:
                raise ControlViewError(f"duplicate readiness row: {name}")
            statuses = row.get("claimed_statuses", [])
            if not isinstance(statuses, list) or any(status not in _STATUSES for status in statuses):
                raise ControlViewError(f"readiness.repositories[{index}] has unsupported claimed statuses")
            state = row.get("review_state")
            if state not in {"STALE_EVIDENCE_PRESENT", "REVIEW_REQUIRED_NOT_AUTHENTICATED"}:
                raise ControlViewError(f"readiness.repositories[{index}] has unsupported review_state")
            readiness_by_name[name.casefold()] = row

    rows = []
    for name in sorted(by_name, key=str.casefold):
        node = by_name[name]
        readiness_row = readiness_by_name.get(name)
        rows.append({
            "repository": node["repository"],
            "default_branch": node["default_branch"],
            "archived": node["archived"],
            "graph_degree": graph_degree.get(name) if graph is not None else None,
            "evidence_review_state": readiness_row.get("review_state") if readiness_row else "NOT_PROVIDED",
            "claimed_statuses": list(readiness_row.get("claimed_statuses", [])) if readiness_row else [],
        })

    return {
        "schema_version": "1.0.0",
        "mode": "SNAPSHOT_ONLY",
        "status": "CONTROL_VIEW_RENDERED",
        "public_lane_only": True,
        "live_status": "NOT_TESTED",
        "rows": rows,
        "summary": {
            "repositories_in_registry": len(rows),
            "repositories_in_graph": graph_node_count,
            "graph_relationship_assertions": edge_count,
            "repositories_with_readiness_rows": len(readiness_by_name),
            "archived_repositories": sum(row["archived"] for row in rows),
        },
        "policy": {
            "private_lane_included": False,
            "live_claims_from_configuration": False,
            "network_access": False,
            "github_api_access": False,
            "external_assets": False,
            "javascript": False,
            "repository_writes": False,
            "deployment": False,
        },
    }


def render_control_view_html(view: Mapping[str, Any]) -> str:
    """Render a self-contained HTML snapshot; no scripts or external resources."""
    if not isinstance(view, Mapping) or view.get("public_lane_only") is not True:
        raise ControlViewError("view must be an explicitly public control-view model")
    rows = view.get("rows")
    summary = view.get("summary")
    if not isinstance(rows, list) or not isinstance(summary, Mapping):
        raise ControlViewError("view rows and summary are required")
    rendered_rows = []
    for row in rows:
        if not isinstance(row, Mapping):
            raise ControlViewError("view rows must contain objects")
        rendered_rows.append(
            "<tr>"
            f"<td>{escape(str(row.get('repository', '')))}</td>"
            f"<td>{escape(str(row.get('default_branch', '')))}</td>"
            f"<td>{'Yes' if row.get('archived') else 'No'}</td>"
            f"<td>{escape(str(row.get('graph_degree') if row.get('graph_degree') is not None else '—'))}</td>"
            f"<td>{escape(str(row.get('evidence_review_state', 'NOT_PROVIDED')))}</td>"
            f"<td>{escape(', '.join(row.get('claimed_statuses', [])))}</td>"
            "</tr>"
        )
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>TRTT VOYAGE — Spider Web Control Snapshot</title>"
        "<style>body{font:15px system-ui,sans-serif;margin:2rem;color:#11152d}"
        "h1{margin-bottom:.25rem}.note{padding:1rem;background:#f4f5f8;border-radius:8px}"
        "table{border-collapse:collapse;width:100%;margin-top:1rem}th,td{padding:.65rem;"
        "border-bottom:1px solid #ddd;text-align:left}th{background:#f4f5f8}"
        "code{overflow-wrap:anywhere}</style></head><body>"
        "<h1>TRTT VOYAGE — Spider Web Control Snapshot</h1>"
        "<p class=\"note\">Static public metadata snapshot only. Live status is NOT TESTED. "
        "No private repositories or live services are included.</p>"
        f"<p>Repositories: {int(summary.get('repositories_in_registry', 0))} · "
        f"Graph nodes: {int(summary.get('repositories_in_graph', 0))} · "
        f"Relationship assertions: {int(summary.get('graph_relationship_assertions', 0))}</p>"
        "<table><thead><tr><th>Repository</th><th>Default branch</th><th>Archived</th>"
        "<th>Graph degree</th><th>Evidence review</th><th>Claimed statuses</th></tr></thead>"
        f"<tbody>{''.join(rendered_rows)}</tbody></table>"
        "</body></html>"
    )
