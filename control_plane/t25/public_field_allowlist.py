def project_public_fields(value):
 allowed={'full_name','repository_id','visibility','archived','fork','default_branch','language','pushed_at','latest_commit_sha','latest_commit_at','connection_status'}
  if not isinstance(value,dict) or value.get('visibility')!='public' or value.get('private') is not False: raise ValueError('public record required')
  return {k:value[k] for k in allowed if k in value}
