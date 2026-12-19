def classify_check_all_exit(exit_code, rows):
    if isinstance(exit_code,bool) or not isinstance(exit_code,int): raise ValueError('exit_code must be integer')
    if not isinstance(rows,list): raise ValueError('rows must be list')
    counts={s:0 for s in ('PASS','FAIL','SKIP','UNKNOWN')}
    for row in rows:
        if not isinstance(row,dict) or row.get('status') not in counts: raise ValueError('invalid result row')
        counts[row['status']]+=1
    if exit_code==0 and counts['FAIL']==0 and counts['UNKNOWN']==0: state='PASS'
    elif exit_code==2 and not rows: state='BLOCKED_PREREQUISITE'
    else: state='FAIL_OR_INCOMPLETE'
    return {'state':state,'exit_code':exit_code,'counts':counts,'full_scan_claim':False}
