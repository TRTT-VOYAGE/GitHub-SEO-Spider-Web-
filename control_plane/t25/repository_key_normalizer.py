def normalize_repository_key(value):
 if not isinstance(value,str) or value.count('/')!=1: raise ValueError('expected owner/name')
  owner,name=value.split('/')
  if not owner.strip() or not name.strip(): raise ValueError('empty owner or repository')
  return owner.strip().lower()+'/'+name.strip().lower()
