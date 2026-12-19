def find_graph_cycle_witness(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  nodes=value.get('nodes'); edges=value.get('edges')
  if not isinstance(nodes,list) or not isinstance(edges,list): raise ValueError('nodes and edges required')
  adj={n:[] for n in nodes}
  for e in edges:
   a,b=e.get('source'),e.get('target')
   if a not in adj or b not in adj: raise ValueError('unknown endpoint')
   adj[a].append(b)
  state={}; stack=[]
  def visit(n):
   state[n]=1; stack.append(n)
   for m in sorted(adj[n]):
    if state.get(m)==1: return stack[stack.index(m):]+[m]
    if state.get(m,0)==0:
     found=visit(m)
     if found: return found
   stack.pop(); state[n]=2; return None
  for n in sorted(nodes):
   if state.get(n,0)==0:
    found=visit(n)
    if found: return found
  return None
