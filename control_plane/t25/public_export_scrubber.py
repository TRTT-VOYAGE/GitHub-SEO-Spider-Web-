def scrub_public_export(value):
 blocked={'token','secret','password','private_repository','private_url','private_metadata','clone_url_private'}
  if not isinstance(value,dict): raise ValueError('record must be object')
  out={k:v for k,v in value.items() if k not in blocked and not k.lower().startswith('private_')}
  if out.get('visibility')!='public': raise ValueError('non-public record rejected')
  return out
