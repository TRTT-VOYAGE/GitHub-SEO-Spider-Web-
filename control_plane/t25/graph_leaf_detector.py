def find_graph_leaves(value):
 if not isinstance(value,dict) or not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('nodes and edges required')
  nodes=set(value['nodes']); outgoing=set()
  for e in value['edges']:
   if not isinstance(e,dict) or e.get('source') not in nodes: raise ValueError('invalid edge source')
   outgoing.add(e['source'])
  return sorted(nodes-outgoing)
