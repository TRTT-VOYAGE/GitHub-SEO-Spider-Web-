def validate_iso_timestamp(value):
 from datetime import datetime
  if not isinstance(value,str): raise ValueError('timestamp must be text')
  try: parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
  except ValueError as exc: raise ValueError('invalid ISO timestamp') from exc
  if parsed.tzinfo is None: raise ValueError('timezone offset required')
  return parsed.isoformat()
