def label_proof_status(value):
 allowed={'PASS','FAIL','NOT_TESTED','NOT_VERIFIED','BLOCKED','OWNER_ATTESTED'}
  if value not in allowed: raise ValueError('unsupported proof status')
  return {'status':value,'claim_is_live':value=='PASS'}
