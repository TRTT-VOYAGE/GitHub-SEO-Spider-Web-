def validate_public_registry_count(value):
 if not isinstance(value,dict): raise ValueError('registry must be object')
  count=value.get('nodes_count'); nodes=value.get('nodes')
  if isinstance(count,bool) or not isinstance(count,int) or not isinstance(nodes,list): raise ValueError('count and nodes required')
  if count!=len(nodes): raise ValueError('registry count mismatch')
  if any(not isinstance(n,dict) or n.get('visibility')!='public' for n in nodes): raise ValueError('public-only registry required')
  return {'count':count,'public_only':True}
