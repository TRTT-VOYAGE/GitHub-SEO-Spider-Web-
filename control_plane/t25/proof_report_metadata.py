def build_proof_report_metadata(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  required=('report_id','generated_at','source_snapshot')
  if any(not isinstance(value.get(k),str) or not value[k] for k in required): raise ValueError('report metadata fields required')
  if value.get('private_identities_included') is not False: raise ValueError('private identity disclosure forbidden')
  return {'report_id':value['report_id'],'generated_at':value['generated_at'],'source_snapshot':value['source_snapshot'],'private_identities_included':False}
