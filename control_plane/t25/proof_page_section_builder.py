def build_proof_page_sections(value):
 if not isinstance(value,dict): raise ValueError('proof metrics must be object')
  required=('total','public_registered','public_connected','private_count_only','not_yet_proven')
  if any(k not in value for k in required): raise ValueError('proof metrics incomplete')
  if value.get('private_identities_included') is not False: raise ValueError('private identity boundary required')
  return [{'heading':'Fleet Reconciliation','value':str(value['total'])},{'heading':'Public Registered','value':str(value['public_registered'])},{'heading':'Public Connected','value':str(value['public_connected'])},{'heading':'Private Count Only','value':str(value['private_count_only'])},{'heading':'Not Yet Proven','value':str(value['not_yet_proven'])}]
