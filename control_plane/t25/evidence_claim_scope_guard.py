def validate_evidence_scope(value):
 allowed={'REPOSITORY_IDENTITY','VISIBILITY','DEFAULT_BRANCH','LATEST_COMMIT','DEPENDENCY_RELATIONSHIP'}
  if value not in allowed: raise ValueError('unsupported evidence claim')
  return {'claim_type':value,'scope_valid':True}
