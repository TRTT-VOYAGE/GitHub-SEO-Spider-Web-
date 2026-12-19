def select_graph_subgraph(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  nodes=value.get('nodes'); edges=value.get('edges'); selected=value.get('selected')
  if not all(isinstance(x,list) for x in (nodes,edges,selected)): raise ValueError('nodes, edges and selected must be lists')
  known=set(nodes); chosen=set(selected)
  if not chosen<=known: raise ValueError('selected node absent')
  rows=[e for e in edges if e.get('source') in chosen and e.get('target') in chosen]
  return {'nodes':sorted(chosen),'edges':rows}
