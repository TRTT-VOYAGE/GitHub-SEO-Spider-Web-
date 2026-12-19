def evaluate_owner_pr_readiness(pr):
    if not isinstance(pr,dict): raise ValueError('pr must be an object')
    state=pr.get('state'); merged=pr.get('merged'); mergeable=pr.get('mergeable'); draft=pr.get('draft')
    if state not in ('open','closed') or not isinstance(merged,bool) or not isinstance(draft,bool): raise ValueError('invalid PR state fields')
    if merged: result='ALREADY_MERGED'
    elif state!='open': result='CLOSED_NOT_MERGED'
    elif mergeable is False: result='OWNER_REVIEW_BLOCKED_CONFLICT_OR_UNKNOWN'
    elif mergeable is True and not draft: result='OWNER_REVIEW_REQUIRED'
    else: result='OWNER_REVIEW_REQUIRED_STATUS_UNKNOWN'
    return {'readiness':result,'assistant_merge_authorized':False,'owner_merge_required':not merged}
