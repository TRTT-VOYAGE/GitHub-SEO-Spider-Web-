def reconcile_check_all_coverage(manifest_names, result_rows):
    if not isinstance(manifest_names,list) or not isinstance(result_rows,list): raise ValueError('inputs must be lists')
    expected={}
    for name in manifest_names:
        if not isinstance(name,str) or name.count('/')!=1: raise ValueError('manifest name must be owner/name')
        if name.casefold() in expected: raise ValueError('duplicate manifest repository')
        expected[name.casefold()]=name
    seen={}
    for row in result_rows:
        if not isinstance(row,dict) or not isinstance(row.get('repository'),str): raise ValueError('invalid result row')
        key=row['repository'].casefold()
        if key in seen: raise ValueError('duplicate result repository')
        seen[key]=row
    missing=sorted((expected[k] for k in set(expected)-set(seen)),key=str.casefold)
    unexpected=sorted((seen[k]['repository'] for k in set(seen)-set(expected)),key=str.casefold)
    return {'expected':len(expected),'scanned':len(set(expected)&set(seen)),'missing':missing,'unexpected':unexpected,'complete':not missing and not unexpected}
