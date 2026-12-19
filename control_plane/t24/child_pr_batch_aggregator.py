def aggregate_child_pr_batch(prs, *, expected_count):
    if not isinstance(prs,list) or isinstance(expected_count,bool) or not isinstance(expected_count,int) or expected_count<0: raise ValueError('invalid batch inputs')
    seen=set(); counts={'OPEN':0,'MERGED':0,'CLOSED_NOT_MERGED':0,'UNKNOWN':0}
    for pr in prs:
        if not isinstance(pr,dict) or not isinstance(pr.get('number'),int): raise ValueError('invalid PR row')
        if pr['number'] in seen: raise ValueError('duplicate PR number')
        seen.add(pr['number'])
        if pr.get('merged') is True: key='MERGED'
        elif pr.get('state')=='open': key='OPEN'
        elif pr.get('state')=='closed': key='CLOSED_NOT_MERGED'
        else: key='UNKNOWN'
        counts[key]+=1
    return {'expected':expected_count,'observed':len(prs),'counts':counts,'complete':len(prs)==expected_count,'merge_performed':False}
