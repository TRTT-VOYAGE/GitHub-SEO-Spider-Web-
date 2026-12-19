def classify_fork_status(value):
 if not isinstance(value,bool): raise ValueError('fork flag must be boolean')
  return 'FORK' if value else 'NON_FORK'
