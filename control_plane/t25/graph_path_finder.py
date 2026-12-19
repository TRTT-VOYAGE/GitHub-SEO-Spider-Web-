def find_graph_path(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  nodes=value.get('nodes'); edges=value.get('edges'); start=value.get('start'); goal=value.get('goal')
  if not isinstance(nodes,list) or start not in nodes or goal not in nodes: raise ValueError('nodes/start/goal invalid')
  adj={n:[] for n in nodes}
  for e in edges:
   if e.get('source') not in adj or e.get('target') not in adj: raise ValueError('unknown endpoint')
   adj[e['source']].append(e['target'])
  queue=[(start,[start])]; visited=set()
  while queue:
   n,path=queue.pop(0)
   if n==goal: return path
   if n in visited: continue
   visited.add(n)
   for nxt in sorted(adj[n]):
    if nxt not in visited: queue.append((nxt,path+[nxt]))
  return None
