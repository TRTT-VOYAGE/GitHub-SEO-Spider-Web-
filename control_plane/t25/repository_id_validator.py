def validate_repository_id(value):
 if isinstance(value,bool) or not isinstance(value,int) or value<=0: raise ValueError('repository id must be positive integer')
  return {'repository_id':value,'valid':True}
