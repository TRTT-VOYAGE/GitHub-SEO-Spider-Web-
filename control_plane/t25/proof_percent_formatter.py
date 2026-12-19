def format_proof_percentage(value):
 if not isinstance(value,dict): raise ValueError('input must be object')
  done=value.get('done'); total=value.get('total')
  if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in (done,total)) or done>total: raise ValueError('invalid progress counts')
  return 'N/A' if total==0 else '{:.2f}%'.format(done*100/total)
