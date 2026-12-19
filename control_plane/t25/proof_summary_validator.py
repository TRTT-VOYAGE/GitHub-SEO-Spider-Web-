def validate_proof_summary(value):
 required=('total','public_registered','public_connected','private_count_only','not_yet_proven')
  if not isinstance(value,dict) or any(k not in value for k in required): raise ValueError('proof summary fields missing')
  vals=[value[k] for k in required]
  if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in vals): raise ValueError('proof counts must be non-negative integers')
  if value['public_connected']>value['public_registered']: raise ValueError('connected exceeds registered')
  if value['total']!=value['public_registered']+value['private_count_only']: raise ValueError('total does not reconcile')
  return {'valid':True,'private_identities_included':False}
