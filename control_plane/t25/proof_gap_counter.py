def calculate_proof_gap(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  total=value.get('expected'); proven=value.get('proven')
  if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (total,proven)) or proven>total: raise ValueError('invalid proof counts')
  return {'expected':total,'proven':proven,'gap':total-proven}
