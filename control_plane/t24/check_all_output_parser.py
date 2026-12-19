def parse_check_all_output(text):
    if not isinstance(text,str): raise ValueError('output must be text')
    rows=[]
    for line in text.splitlines():
        if not line.strip(): continue
        parts=line.split('\t')
        if len(parts)!=3: raise ValueError('each output row must have name, status and detail separated by tabs')
        name,status,detail=parts
        if name.count('/')!=1 or status not in ('PASS','FAIL','SKIP','UNKNOWN'): raise ValueError('invalid check-all row')
        rows.append({'repository':name,'status':status,'detail':detail})
    return rows
