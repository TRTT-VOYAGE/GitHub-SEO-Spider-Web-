def summarize_degree_distribution(value):
 if not isinstance(value,list) or any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in value): raise ValueError('degrees must be non-negative integers')
  from collections import Counter
  counts=Counter(value)
  return {'node_count':len(value),'histogram':dict(sorted(counts.items())),'max_degree':max(value,default=0)}
