def classify_registry_source_age(value):
 if isinstance(value,bool) or not isinstance(value,int) or value<0: raise ValueError('age days must be non-negative integer')
  return {'age_days':value,'freshness':'CURRENT' if value<=7 else ('AGING' if value<=30 else 'STALE'),'live_verification_claim':False}
