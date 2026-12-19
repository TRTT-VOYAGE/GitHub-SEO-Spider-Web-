def validate_evidence_id(value):
 if not isinstance(value,str) or len(value)<4 or len(value)>128 or not value.replace('-','').replace('_','').isalnum(): raise ValueError('invalid evidence id')
  return value
