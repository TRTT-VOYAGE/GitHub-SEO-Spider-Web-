def validate_evidence_locator(value):
 if not isinstance(value,str) or not value.startswith(('source:','https://github.com/')) or '..' in value: raise ValueError('unsupported evidence locator')
  return value
