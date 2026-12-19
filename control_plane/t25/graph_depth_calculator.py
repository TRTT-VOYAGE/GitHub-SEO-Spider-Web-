def calculate_graph_depth(value):
 if not isinstance(value,dict) or not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('nodes and edges required')
  nodes=set(value['nodes']); indegree={n:0 for n in nodes}; adj={n:[] for n in nodes}
  for e in value['edges']:
   a,b=e.get('source'),e.get('target')
   if a not in nodes or b not in nodes: raise ValueError('unknown endpoint')
   adj[a].append(b); indegree[b]+=1
  q=sorted(n for n in nodes if indegree[n]==0); depth={n:0 for n in q}; seen=0
  while q:
   n=q.pop(0); seen+=1
   for m in sorted(adj[n]):
    depth[m]=max(depth.get(m,0),depth[n]+1); indegree[m]-=1
    if indegree[m]==0: q.append(m); q.sort()
  if seen!=len(nodes): raise ValueError('cycle detected')
  return {'max_depth':max(depth.values(),default=0),'depth_by_node':depth}
