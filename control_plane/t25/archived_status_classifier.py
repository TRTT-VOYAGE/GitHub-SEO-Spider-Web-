def classify_archived_status(value):
 if not isinstance(value,bool): raise ValueError('archived flag must be boolean')
  return 'ARCHIVED' if value else 'ACTIVE'
