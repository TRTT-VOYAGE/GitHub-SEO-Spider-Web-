def normalize_checkall_status(value):
 mapping={'success':'PASS','passed':'PASS','failure':'FAIL','failed':'FAIL','skipped':'SKIP','unknown':'UNKNOWN'}
  if not isinstance(value,str): raise ValueError('status must be text')
  key=value.strip().lower()
  if key not in mapping: raise ValueError('unknown check-all status')
  return mapping[key]
