def validate_repository_name(value):
 if not isinstance(value,str) or value.count('/')!=1: raise ValueError('expected owner/name')
  owner,name=value.split('/')
  if not owner or not name or any(c.isspace() for c in value) or name.endswith('.git'): raise ValueError('invalid repository name')
  return value
