"""Descriptive contract-regression check for one flat, optional string addition.

Use a JSONL of paired old/new raw outputs and known labels. The guard deliberately
rejects out-of-scope schemas instead of assuming generic projection compatibility.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from scoring import decode, norm


def verify_contract(old, new):
    for schema in (old,new):
        if set(schema)!={'type','properties','required','additionalProperties'} or schema['type']!='object' or schema['additionalProperties'] is not False:
            raise ValueError('Only closed flat object contracts are handled')
        if not isinstance(schema['properties'],dict) or not isinstance(schema['required'],list):
            raise ValueError('Expected properties and required')
        if any(s!={'type':'string'} for s in schema['properties'].values()):
            raise ValueError('Only string properties are handled')
        if len(schema['required'])!=len(set(schema['required'])):
            raise ValueError('Duplicate required key')
    old_keys, new_keys = set(old['properties']), set(new['properties'])
    added = new_keys - old_keys
    if not old_keys or not old_keys <= new_keys or old_keys!=set(old['required']) or old_keys!=set(new['required']) or len(added)!=1:
        raise ValueError('A revision must add one optional key and keep all required keys unchanged')
    return next(iter(added))


def check(records):
    count=Counter({k:0 for k in ('requests','old_invalid','upgraded_invalid','old_exact','upgraded_legacy_exact',
                                'legacy_lost','legacy_lost_both_valid','legacy_recovered','extension_present','extension_absent',
                                'valid_grounded_omission','valid_unsupported_emission','extended_exact')})
    ids=set()
    for row in records:
        key=row['id']
        if key in ids:
            raise ValueError('Repeated request ID')
        ids.add(key)
        old,new=row['old_schema'],row['new_schema']
        field=verify_contract(old,new)
        gold=row['gold']
        if gold.keys()!=new['properties'].keys() or any(not isinstance(gold[k],str) for k in old['properties']) or not (gold[field] is None or isinstance(gold[field],str)):
            raise ValueError('Gold values must cover both contracts; missing extension is JSON null')
        old_obj, new_obj=decode(row['old_text'],old),decode(row['new_text'],new)
        old_ok=old_obj is not None and all(norm(old_obj[k])==norm(gold[k]) for k in old['properties'])
        new_ok=new_obj is not None and all(norm(new_obj[k])==norm(gold[k]) for k in old['properties'])
        present=gold[field] is not None
        count.update(requests=1, old_invalid=old_obj is None, upgraded_invalid=new_obj is None,
                     old_exact=old_ok, upgraded_legacy_exact=new_ok, legacy_lost=old_ok and not new_ok,
                     legacy_lost_both_valid=old_ok and new_obj is not None and not new_ok,
                     legacy_recovered=not old_ok and new_ok, extension_present=present,extension_absent=not present,
                     valid_grounded_omission=present and new_obj is not None and field not in new_obj,
                     valid_unsupported_emission=not present and new_obj is not None and field in new_obj,
                     extended_exact=new_ok and norm(new_obj.get(field))==norm(gold[field]))
    return dict(count)


def export_pairs(inputs, logs, arm):
    rows={r['id']:r for r in map(json.loads,inputs.read_bytes().splitlines())}
    for run in map(json.loads,logs.read_bytes().splitlines()):
        row=rows[run['id']]
        baseline, upgraded=run['results']['base_strict'],run['results'][arm]
        yield dict(id=row['id'],old_schema=baseline['schema'],new_schema=upgraded['schema'],old_text=baseline['text'],
                   new_text=upgraded['text'],gold={f['name']:f['value'] for f in row['core']+[row['extension']]})


def main():
    cli=argparse.ArgumentParser(description=__doc__); commands=cli.add_subparsers(dest='mode',required=True)
    evaluation=commands.add_parser('evaluate');evaluation.add_argument('pairs',type=Path)
    export=commands.add_parser('from-study'); export.add_argument('inputs',type=Path); export.add_argument('logs',type=Path); export.add_argument('arm')
    a=cli.parse_args()
    if a.mode=='from-study':
        for p in export_pairs(a.inputs,a.logs,a.arm): print(json.dumps(p,ensure_ascii=True))
    else:
        print(json.dumps(check(map(json.loads,a.pairs.read_bytes().splitlines())),indent=2))

if __name__=='__main__': main()
