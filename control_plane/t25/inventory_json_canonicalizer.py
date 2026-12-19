def canonicalize_inventory_json(value):
 import json
  if not isinstance(value,list): raise ValueError('inventory must be list')
  for row in value:
   if not isinstance(row,dict) or row.get('visibility')!='public': raise ValueError('public inventory rows only')
   if not isinstance(row.get('full_name'),str): raise ValueError('full_name required')
  rows=sorted(value,key=lambda r:r['full_name'].casefold())
  return json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False)
