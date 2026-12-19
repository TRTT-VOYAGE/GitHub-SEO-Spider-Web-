def classify_visibility(value):
 if not isinstance(value,bool): raise ValueError('private flag must be boolean')
  return 'PRIVATE' if value else 'PUBLIC'
