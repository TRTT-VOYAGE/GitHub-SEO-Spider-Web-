def fingerprint_public_manifest(value):
 import hashlib,json
  if not isinstance(value,dict) or value.get('scope')!='public_non_fork_only' or not isinstance(value.get('repositories'),list): raise ValueError('public manifest required')
  raw=json.dumps(value,sort_keys=True,separators=(',',':')).encode()
  return {'sha256':hashlib.sha256(raw).hexdigest(),'count':len(value['repositories']),'authenticity_proven':False}
