def validate_evidence_status(value):
 allowed={'DISCOVERED','ASSERTED','INDEPENDENTLY_VERIFIED','ELIGIBLE','ONBOARDED','LIVE_VERIFIED'}
  if value not in allowed: raise ValueError('unknown evidence status')
  return {'status':value,'promotion_performed':False}
