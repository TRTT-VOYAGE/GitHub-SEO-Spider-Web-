def classify_registry_delta(value):
 if not isinstance(value,dict) or not isinstance(value.get('before'),list) or not isinstance(value.get('after'),list): raise ValueError('before and after lists required')
  norm=lambda rows:{x.casefold() for x in rows if isinstance(x,str)}
  a,b=norm(value['before']),norm(value['after'])
  return {'added':sorted(b-a),'removed':sorted(a-b),'unchanged':len(a&b)}
