def render_inventory_csv(value):
 import csv,io
  if not isinstance(value,list): raise ValueError('inventory must be list')
  fields=('full_name','visibility','default_branch','language','connection_status')
  output=io.StringIO(); writer=csv.DictWriter(output,fieldnames=fields,extrasaction='ignore',lineterminator='\n'); writer.writeheader()
  for row in value:
   if not isinstance(row,dict) or row.get('visibility')!='public': raise ValueError('public inventory rows only')
   writer.writerow(row)
  return output.getvalue()
