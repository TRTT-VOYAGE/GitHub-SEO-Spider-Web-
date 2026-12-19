def reconcile_private_count(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  public=value.get('public_count'); private=value.get('private_count'); total=value.get('expected_total',104)
  if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (public,private,total)): raise ValueError('counts must be non-negative integers')
  return {'public_count':public,'private_count_only':private,'total':public+private,'expected_total':total,'reconciled':public+private==total,'private_names_disclosed':False}
