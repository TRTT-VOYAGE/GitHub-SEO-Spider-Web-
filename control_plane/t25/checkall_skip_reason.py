def validate_checkall_skip_reason(value):
 allowed={'PRIVATE_LANE_EXCLUDED','FORK_EXCLUDED','ARCHIVED_POLICY','OUT_OF_SCOPE','PREREQUISITE_MISSING','OWNER_HOLD'}
  if not isinstance(value,str) or value not in allowed: raise ValueError('explicit skip reason required')
  return {'skip_reason':value,'counts_as_connected':False}
