def normalize_primary_language(value):
 if value is None: return 'UNKNOWN'
  if not isinstance(value,str) or not value.strip(): raise ValueError('language must be non-empty text or null')
  return value.strip()
