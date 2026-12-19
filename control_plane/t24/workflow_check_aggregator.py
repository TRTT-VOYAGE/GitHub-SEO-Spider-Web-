AUTHORIZED={'GUP Spider Web Quality Gates','Master Trigger Partitioner','Child PR SHA Integrity'}
def aggregate_authorized_checks(checks):
    if not isinstance(checks,list): raise ValueError('checks must be a list')
    rows=[]
    for row in checks:
        if not isinstance(row,dict) or row.get('name') not in AUTHORIZED: continue
        status=row.get('conclusion') if row.get('status')=='completed' else 'IN_PROGRESS'
        rows.append({'name':row['name'],'status':status,'head_sha':row.get('head_sha')})
    counts={'SUCCESS':0,'FAILURE':0,'IN_PROGRESS':0,'OTHER':0}
    for row in rows:
        if row['status'] in counts: counts[row['status']]+=1
        else: counts['OTHER']+=1
    return {'checks':rows,'counts':counts,'all_authorized_success':bool(rows) and counts['SUCCESS']==len(rows),'unrelated_workflows_included':False}
