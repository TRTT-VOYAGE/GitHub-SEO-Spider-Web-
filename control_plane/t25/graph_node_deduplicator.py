def deduplicate_graph_nodes(value):
 if not isinstance(value,list) or any(not isinstance(x,str) or x.count('/')!=1 for x in value): raise ValueError('nodes must be owner/name list')
  seen=set(); result=[]
  for x in value:
   key=x.casefold()
   if key not in seen: seen.add(key); result.append(x)
  return result
