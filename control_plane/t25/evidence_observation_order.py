def validate_observation_order(value):
 if not isinstance(value,(list,tuple)) or any(isinstance(x,bool) or not isinstance(x,int) for x in value): raise ValueError('timestamps must be integer epoch values')
  if list(value)!=sorted(value): raise ValueError('observations must be chronological')
  return {'ordered':True,'count':len(value)}
