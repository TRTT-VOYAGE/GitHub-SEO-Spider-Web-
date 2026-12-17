"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const {
  isPublicRepository,
  filterRepositories,
  validateRegistry
} = require("../assets/js/public-repository-directory.js");

const records = [
  {
    id: "TRTT-VOYAGE/TRTT-CLIENTFLOW",
    name: "TRTT-CLIENTFLOW",
    url: "https://github.com/TRTT-VOYAGE/TRTT-CLIENTFLOW",
    visibility: "public",
    project_category: "crm_product",
    hub: "crm_product",
    audit_status: "METADATA_ONLY_NOT_AUDITED"
  },
  {
    id: "TRTT-VOYAGE/TheRules",
    name: "TheRules",
    url: "https://github.com/TRTT-VOYAGE/TheRules",
    visibility: "public",
    project_category: "governance",
    hub: "governance"
  },
  {
    id: "TRTT-VOYAGE/Private-Record",
    name: "Private-Record",
    url: "https://github.com/TRTT-VOYAGE/Private-Record",
    visibility: "private",
    project_category: "secret"
  },
  {
    id: "TRTT-VOYAGE/Bad-Link",
    name: "Bad-Link",
    url: "https://example.com/TRTT-VOYAGE/Bad-Link",
    visibility: "public"
  }
];

test("accepts only canonical public GitHub repository records", () => {
  assert.equal(isPublicRepository(records[0]), true);
  assert.equal(isPublicRepository(records[2]), false);
  assert.equal(isPublicRepository(records[3]), false);
});

test("validates a registry and excludes non-public or malformed records", () => {
  const valid = validateRegistry({ schema_version: "1.0.0", nodes: records });
  assert.deepEqual(valid.map((record) => record.name), ["TRTT-CLIENTFLOW", "TheRules"]);
});

test("rejects malformed registry payloads", () => {
  assert.throws(() => validateRegistry(null), /nodes array/);
  assert.throws(() => validateRegistry({ nodes: [] }), /no valid public/);
});

test("filters by case-insensitive query", () => {
  const result = filterRepositories(records, { query: "client" });
  assert.deepEqual(result.map((record) => record.name), ["TRTT-CLIENTFLOW"]);
});

test("filters by category and hub", () => {
  const result = filterRepositories(records, { category: "governance", hub: "governance" });
  assert.deepEqual(result.map((record) => record.name), ["TheRules"]);
});

test("sorts visible repositories alphabetically", () => {
  const result = filterRepositories(records, {});
  assert.deepEqual(result.map((record) => record.name), ["TheRules", "TRTT-CLIENTFLOW"]);
});
