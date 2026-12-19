def build_spider_web_handoff(*,snapshot_status,coverage,private_count,check_all_state,pr_batch):
    if snapshot_status not in ('PASS','FAIL','NOT_TESTED'): raise ValueError('invalid snapshot status')
    if not isinstance(coverage,dict) or not isinstance(pr_batch,dict): raise ValueError('coverage and pr_batch must be objects')
    if isinstance(private_count,bool) or not isinstance(private_count,int) or private_count<0: raise ValueError('private_count must be non-negative integer')
    return {'snapshot_status':snapshot_status,'public_coverage':dict(coverage),'private_count_only':private_count,'private_identities_included':False,'check_all_state':check_all_state,'child_pr_batch':dict(pr_batch),'production_ready':False,'owner_acceptance_required':True,'deployment_authorized':False}
