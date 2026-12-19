def build_graph_edge_key(value):
 if not isinstance(value,dict): raise ValueError('edge must be object')
  a,b=value.get('source'),value.get('target')
  if not all(isinstance(x,str) and x.count('/')==1 for x in (a,b)): raise ValueError('edge endpoints must be owner/name')
  return a.casefold()+'->'+b.casefold()
