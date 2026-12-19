def reverse_graph_edges(value):
 if not isinstance(value,list): raise ValueError('edges must be list')
  out=[]
  for e in value:
   if not isinstance(e,dict) or not isinstance(e.get('source'),str) or not isinstance(e.get('target'),str): raise ValueError('invalid edge')
   out.append({'source':e['target'],'target':e['source'],'claim_status':e.get('claim_status','ASSERTED')})
  return out
