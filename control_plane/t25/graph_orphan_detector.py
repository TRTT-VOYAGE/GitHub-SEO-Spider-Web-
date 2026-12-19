def find_graph_orphans(value):
 if not isinstance(value,dict) or not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('nodes and edges required')
  nodes={x.casefold() for x in value['nodes'] if isinstance(x,str)}
  touched=set()
  for e in value['edges']:
   if not isinstance(e,dict): raise ValueError('invalid edge')
   touched.update((str(e.get('source','')).casefold(),str(e.get('target','')).casefold()))
  return sorted(nodes-touched)
