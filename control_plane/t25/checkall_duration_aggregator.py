def aggregate_checkall_durations(value):
 if not isinstance(value,list) or any(isinstance(x,bool) or not isinstance(x,(int,float)) or x<0 for x in value): raise ValueError('durations must be non-negative numbers')
  return {'count':len(value),'total_seconds':sum(value),'max_seconds':max(value,default=0),'average_seconds':sum(value)/len(value) if value else 0}
