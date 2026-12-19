def assert_no_private_identity_fields(value):
    blocked = {
        "repository", "full_name", "repository_id", "url", "clone_url",
        "html_url", "commit_sha", "code", "metadata",
    }
    if not isinstance(value, dict):
        raise ValueError("export must be object")

    private_count_key = next(
        (key for key in value if key.lower() == "private_count"), None
    )
    if private_count_key is not None:
        count = value[private_count_key]
        identities_included = next(
            (item for key, item in value.items() if key.lower() == "identities_included"),
            None,
        )
        if type(count) is not int or count < 0 or identities_included is not False:
            raise ValueError("private_count must be a non-negative aggregate with identities excluded")

    leaks = sorted(
        key for key in value
        if key.lower() in blocked
        or (key.lower().startswith("private_") and key.lower() != "private_count")
    )
    if leaks:
        raise ValueError("private identity fields present: " + ",".join(leaks))
    return {"safe": True, "field_count": len(value)}
