def validate_graph_node_key(value):
 if not isinstance(value,str) or value.count('/')!=1: raise ValueError('node key must be owner/name')
  owner,name=value.split('/')
  if not owner or not name or value!=value.strip(): raise ValueError('invalid node key')
  return owner.lower()+'/'+name.lower()
