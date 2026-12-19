def classify_push_age(value):
 if isinstance(value,bool) or not isinstance(value,int) or value<0: raise ValueError('age days must be non-negative integer')
  return 'FRESH' if value<=30 else ('AGING' if value<=90 else 'STALE')
