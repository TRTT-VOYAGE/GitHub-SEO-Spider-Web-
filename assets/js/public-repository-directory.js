(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.TRTTSpiderDirectory = api;
  if (root.document) api.mount(root.document);
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const REGISTRY_URL =
    "https://raw.githubusercontent.com/TRTT-VOYAGE/TheRules/main/registry/public-spider-web-graph.json";

  function isPublicRepository(record) {
    if (!record || record.visibility !== "public") return false;
    if (typeof record.id !== "string" || !/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(record.id)) return false;
    if (typeof record.url !== "string") return false;
    return record.url.replace(/\/$/, "") === "https://github.com/" + record.id;
  }

  function filterRepositories(records, filters) {
    const options = filters || {};
    const query = String(options.query || "").trim().toLowerCase();
    const category = options.category || "all";
    const hub = options.hub || "all";

    return records
      .filter(isPublicRepository)
      .filter(function (record) {
        const recordCategory = record.project_category || "not_classified";
        const recordHub = record.hub || "unassigned";
        const searchable = [
          record.name,
          record.id,
          record.project_category,
          record.hub,
          record.classification
        ].join(" ").toLowerCase();

        return (!query || searchable.includes(query)) &&
          (category === "all" || recordCategory === category) &&
          (hub === "all" || recordHub === hub);
      })
      .sort(function (a, b) {
        return String(a.name || a.id).localeCompare(String(b.name || b.id));
      });
  }

  function validateRegistry(registry) {
    if (!registry || typeof registry !== "object" || !Array.isArray(registry.nodes)) {
      throw new Error("The registry payload is missing its nodes array.");
    }
    const records = registry.nodes.filter(isPublicRepository);
    if (!records.length) throw new Error("The registry contains no valid public repository records.");
    return records;
  }

  function addOptions(select, values, labels) {
    values.forEach(function (value) {
      const option = select.ownerDocument.createElement("option");
      option.value = value;
      option.textContent = labels && labels[value] ? labels[value] : value.replace(/_/g, " ");
      select.appendChild(option);
    });
  }

  function createCard(document, record) {
    const card = document.createElement("article");
    card.className = "card directory-card";

    const top = document.createElement("div");
    top.className = "card-top";
    const tag = document.createElement("span");
    tag.className = "number";
    tag.textContent = "PUBLIC REPOSITORY";
    const arrow = document.createElement("span");
    arrow.className = "arrow";
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "↗";
    top.append(tag, arrow);

    const link = document.createElement("a");
    link.href = record.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.className = "directory-repo-link";
    const heading = document.createElement("h3");
    heading.textContent = record.name || record.id;
    link.appendChild(heading);

    const category = document.createElement("p");
    category.className = "directory-meta";
    category.textContent = "Category: " + (record.project_category || "Not classified").replace(/_/g, " ");

    const hub = document.createElement("p");
    hub.className = "directory-meta";
    hub.textContent = "Hub: " + (record.hub || "Unassigned").replace(/_/g, " ") +
      " · Default branch: " + (record.default_branch || "Not supplied");

    const evidence = document.createElement("span");
    evidence.className = "status";
    evidence.textContent = record.audit_status === "METADATA_ONLY_NOT_AUDITED"
      ? "Metadata only · code not audited"
      : "Audit status not supplied";

    card.append(top, link, category, hub, evidence);
    return card;
  }

  function mount(document) {
    const search = document.getElementById("repository-search");
    const categorySelect = document.getElementById("repository-category");
    const hubSelect = document.getElementById("repository-hub");
    const status = document.getElementById("directory-status");
    const grid = document.getElementById("public-repository-grid");
    if (!search || !categorySelect || !hubSelect || !status || !grid) return;

    function showMessage(message) {
      status.textContent = message;
      grid.replaceChildren();
    }

    rootFetch(document).then(function (registry) {
      const records = validateRegistry(registry);
      const categories = Array.from(new Set(records.map(function (r) {
        return r.project_category || "not_classified";
      }))).sort();
      const hubs = Array.from(new Set(records.map(function (r) {
        return r.hub || "unassigned";
      }))).sort();

      addOptions(categorySelect, categories, { not_classified: "Not classified" });
      addOptions(hubSelect, hubs, { unassigned: "Unassigned" });

      function render() {
        const visible = filterRepositories(records, {
          query: search.value,
          category: categorySelect.value,
          hub: hubSelect.value
        });
        status.textContent = "Showing " + visible.length + " of " + records.length +
          " public repositories · registry snapshot " + (registry.observed_date || "date not supplied") +
          ". Private records are excluded. Metadata only; code not audited.";
        grid.replaceChildren.apply(grid, visible.map(function (record) {
          return createCard(document, record);
        }));
        if (!visible.length) {
          const empty = document.createElement("p");
          empty.className = "directory-meta";
          empty.textContent = "No public repositories match these filters.";
          grid.appendChild(empty);
        }
      }

      search.addEventListener("input", render);
      categorySelect.addEventListener("change", render);
      hubSelect.addEventListener("change", render);
      render();
    }).catch(function () {
      showMessage("The public registry could not be loaded. The curated repository links above remain available; no private data was requested.");
    });
  }

  function rootFetch(document) {
    const fetcher = document.defaultView && document.defaultView.fetch
      ? document.defaultView.fetch.bind(document.defaultView)
      : (typeof fetch === "function" ? fetch : null);
    if (!fetcher) return Promise.reject(new Error("Fetch is unavailable."));
    return fetcher(REGISTRY_URL, { headers: { Accept: "application/json" } }).then(function (response) {
      if (!response.ok) throw new Error("Registry request failed.");
      return response.json();
    });
  }

  return {
    REGISTRY_URL: REGISTRY_URL,
    isPublicRepository: isPublicRepository,
    filterRepositories: filterRepositories,
    validateRegistry: validateRegistry,
    mount: mount
  };
});
