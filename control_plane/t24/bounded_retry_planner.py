def plan_bounded_retry(attempt, *, max_attempts=4, retry_after=None, base_delay=2, max_delay=60):
    for key,value in [('attempt',attempt),('max_attempts',max_attempts),('base_delay',base_delay),('max_delay',max_delay)]:
        if isinstance(value,bool) or not isinstance(value,int) or value<0: raise ValueError(key+' must be a non-negative integer')
    if max_attempts<1 or attempt<1 or max_delay<base_delay: raise ValueError('invalid retry bounds')
    if attempt>=max_attempts: return {'retry':False,'delay_seconds':None,'reason':'ATTEMPTS_EXHAUSTED'}
    delay=min(max_delay,base_delay*(2**(attempt-1)))
    if retry_after is not None:
        if isinstance(retry_after,bool) or not isinstance(retry_after,int) or retry_after<0: raise ValueError('retry_after must be non-negative integer')
        delay=min(max_delay,max(delay,retry_after))
    return {'retry':True,'delay_seconds':delay,'reason':'BOUNDED_BACKOFF'}
