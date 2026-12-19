def validate_owner_name(value):
 if not isinstance(value,str) or not value or len(value)>39 or value[0]=='-' or value[-1]=='-' or '--' in value: raise ValueError('invalid owner name')
  if not all(c.isalnum() or c=='-' for c in value): raise ValueError('invalid owner characters')
  return value
