def calculate_graph_density(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  n=value.get('node_count'); e=value.get('edge_count')
  if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (n,e)): raise ValueError('counts must be non-negative integers')
  maximum=n*(n-1)
  if e>maximum: raise ValueError('edge count exceeds simple directed graph maximum')
  return {'nodes':n,'edges':e,'density':(e/maximum if maximum else 0.0)}
