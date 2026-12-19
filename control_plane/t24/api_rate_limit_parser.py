def parse_rate_limit_headers(headers):
    if not isinstance(headers,dict): raise ValueError('headers must be a mapping')
    def integer(name):
        value=headers.get(name)
        if value is None: return None
        try: result=int(value)
        except (TypeError,ValueError) as exc: raise ValueError(name+' must be an integer') from exc
        if result<0: raise ValueError(name+' cannot be negative')
        return result
    return {'limit':integer('x-ratelimit-limit'),'remaining':integer('x-ratelimit-remaining'),'reset_epoch':integer('x-ratelimit-reset'),'retry_after':integer('retry-after'),'rate_limit_state':'UNKNOWN' if headers.get('x-ratelimit-remaining') is None else ('EXHAUSTED' if integer('x-ratelimit-remaining')==0 else 'AVAILABLE')}
