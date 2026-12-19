def filter_graph_self_loops(value):
 if not isinstance(value,list): raise ValueError('edges must be list')
  for e in value:
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('target'),str): raise ValueError('invalid edge')
  return [e for e in value if e['source'].casefold()!=e['target'].casefold()]
