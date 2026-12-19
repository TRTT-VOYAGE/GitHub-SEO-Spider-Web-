def classify_rate_limit_state(value):
 if not isinstance(value,dict): raise ValueError('headers must be object')
  remaining=value.get('remaining')
  if remaining is None: return 'UNKNOWN'
  if isinstance(remaining,bool) or not isinstance(remaining,int) or remaining<0: raise ValueError('remaining must be non-negative integer')
  return 'EXHAUSTED' if remaining==0 else ('LOW' if remaining<100 else 'AVAILABLE')
