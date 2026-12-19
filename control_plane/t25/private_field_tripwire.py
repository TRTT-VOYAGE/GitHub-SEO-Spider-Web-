def assert_no_private_identity_fields(value):
 blocked={'repository','full_name','repository_id','url','clone_url','html_url','commit_sha','code','metadata'}
  if not isinstance(value,dict): raise ValueError('export must be object')
  leaks=sorted(k for k in value if k.lower() in blocked or k.lower().startswith('private_'))
  if leaks: raise ValueError('private identity fields present: '+','.join(leaks))
  return {'safe':True,'field_count':len(value)}
