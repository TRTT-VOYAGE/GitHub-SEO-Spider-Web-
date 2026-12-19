def validate_checkall_row(value):
 if not isinstance(value,dict): raise ValueError('row must be object')
  if not isinstance(value.get('repository'),str) or value['repository'].count('/')!=1: raise ValueError('repository must be owner/name')
  if value.get('status') not in {'PASS','FAIL','SKIP','UNKNOWN'}: raise ValueError('invalid status')
  return {'repository':value['repository'],'status':value['status'],'detail':str(value.get('detail',''))}
