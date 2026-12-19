def validate_evidence_digest(value):
 if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value.lower()): raise ValueError('expected SHA-256 hex digest')
  return value.lower()
