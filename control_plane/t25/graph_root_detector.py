def find_graph_roots(value):
 if not isinstance(value,dict) or not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('nodes and edges required')
  nodes=set(value['nodes']); incoming=set()
  for e in value['edges']:
   if not isinstance(e,dict) or e.get('target') not in nodes: raise ValueError('invalid edge target')
   incoming.add(e['target'])
  return sorted(nodes-incoming)
