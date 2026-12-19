def summarize_graph_components(value):
 if not isinstance(value,list) or any(not isinstance(c,list) for c in value): raise ValueError('components must be list of lists')
  flat=[n for c in value for n in c]
  if len(flat)!=len(set(flat)): raise ValueError('node appears in multiple components')
  return {'component_count':len(value),'node_count':len(flat),'largest_component':max((len(c) for c in value),default=0)}
