def deduplicate_graph_edges(value):
 if not isinstance(value,list): raise ValueError('edges must be list')
  result={}
  for e in value:
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('target'),str): raise ValueError('invalid edge')
   k=(e['source'].casefold(),e['target'].casefold())
   result.setdefault(k,e)
  return [result[k] for k in sorted(result)]
