def validate_evidence_payload_size(value):
 if isinstance(value,bool) or not isinstance(value,int) or value<0: raise ValueError('payload size must be non-negative integer')
  if value>10485760: raise ValueError('payload exceeds 10 MiB limit')
  return {'bytes':value,'within_limit':True}
