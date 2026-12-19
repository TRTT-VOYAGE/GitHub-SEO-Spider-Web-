def validate_graph_snapshot_shape(value):
 if not isinstance(value,dict): raise ValueError('snapshot must be object')
  if value.get('schema_version')!='1.0.0' or value.get('scope')!='public_lane_only': raise ValueError('unsupported schema or scope')
  if not isinstance(value.get('nodes'),list) or not isinstance(value.get('edges'),list): raise ValueError('nodes and edges must be arrays')
  if value.get('private_identities_included') is not False: raise ValueError('private identity boundary must be explicit')
  return {'valid':True,'nodes':len(value['nodes']),'edges':len(value['edges'])}
