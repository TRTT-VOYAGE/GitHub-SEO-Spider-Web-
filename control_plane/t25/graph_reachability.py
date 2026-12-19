def calculate_graph_reachability(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  nodes=value.get('nodes'); edges=value.get('edges'); start=value.get('start')
  if not isinstance(nodes,list) or start not in nodes: raise ValueError('unknown start node')
  adj={n:[] for n in nodes}
  for e in edges:
   a,b=e.get('source'),e.get('target')
   if a not in adj or b not in adj: raise ValueError('unknown endpoint')
   adj[a].append(b)
  seen=set(); todo=[start]
  while todo:
   n=todo.pop()
   if n in seen: continue
   seen.add(n); todo.extend(adj[n])
  return sorted(seen)
