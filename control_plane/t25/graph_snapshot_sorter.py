def sort_graph_snapshot(value):
 if not isinstance(value,dict) or not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('snapshot nodes and edges required')
  nodes=sorted(value['nodes'],key=lambda x:str(x.get('repository','')).casefold())
  edges=sorted(value['edges'],key=lambda x:(str(x.get('source','')).casefold(),str(x.get('target','')).casefold()))
  return {'nodes':nodes,'edges':edges,'canonical_order':True}
