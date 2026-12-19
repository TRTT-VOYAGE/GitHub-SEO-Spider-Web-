def classify_evidence_freshness(value):
 if isinstance(value,bool) or not isinstance(value,int) or value<0: raise ValueError('age must be non-negative integer')
  return 'FRESH' if value<=1 else ('CURRENT' if value<=30 else 'STALE')
