def classify_checkall_failure(value):
 allowed={'AUTH_REQUIRED','RATE_LIMITED','NOT_FOUND','NETWORK_ERROR','INVALID_MANIFEST','PREREQUISITE_MISSING','REMOTE_ERROR'}
  if value not in allowed: raise ValueError('unknown failure class')
  return {'failure_class':value,'retryable':value in {'RATE_LIMITED','NETWORK_ERROR','REMOTE_ERROR','AUTH_REQUIRED'}}
