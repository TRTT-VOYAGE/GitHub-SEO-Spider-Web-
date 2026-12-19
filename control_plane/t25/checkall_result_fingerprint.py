def fingerprint_checkall_results(value):
 import hashlib,json
  if not isinstance(value,list) or any(not isinstance(x,dict) for x in value): raise ValueError('result rows required')
  raw=json.dumps(value,sort_keys=True,separators=(',',':')).encode()
  return {'sha256':hashlib.sha256(raw).hexdigest(),'row_count':len(value),'source_authenticated':False}
