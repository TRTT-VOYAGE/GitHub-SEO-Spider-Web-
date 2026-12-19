def validate_commit_sha(value):
 if not isinstance(value,str) or len(value) not in (40,64) or any(c not in '0123456789abcdefABCDEF' for c in value): raise ValueError('expected 40 or 64 hex characters')
  return value.lower()
