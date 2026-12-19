def normalize_default_branch(value):
 if not isinstance(value,str) or not value or value.startswith('/') or '..' in value or '//' in value or any(c.isspace() for c in value): raise ValueError('invalid branch name')
  return value.strip()
