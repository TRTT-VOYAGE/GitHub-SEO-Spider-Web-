def topological_graph_order(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  nodes=value.get('nodes'); edges=value.get('edges')
  if not isinstance(nodes,list) or not isinstance(edges,list) or len(set(nodes))!=len(nodes): raise ValueError('invalid nodes or edges')
  indeg={n:0 for n in nodes}; adj={n:[] for n in nodes}
  for e in edges:
   a,b=e.get('source'),e.get('target')
   if a not in indeg or b not in indeg: raise ValueError('unknown endpoint')
   adj[a].append(b); indeg[b]+=1
  q=sorted(n for n in nodes if indeg[n]==0); order=[]
  while q:
   n=q.pop(0); order.append(n)
   for m in sorted(adj[n]):
    indeg[m]-=1
    if indeg[m]==0: q.append(m); q.sort()
  if len(order)!=len(nodes): raise ValueError('cycle detected')
  return order
