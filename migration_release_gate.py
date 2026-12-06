"""Compare two revisions of a flat extraction interface against paired evidence.

Input: one JSON object per request with id, contract, gold (core and optional),
reference_text, candidate_text. The contract has type, properties, required,
and additionalProperties. JSON null in gold means the optional key is absent.
Invalid, omission and unsupported insertion are disjoint response outcomes.
"""
import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from contract_gate import verify_contract
from scoring import decode, norm


def measure(raw, schema, gold, ext):
    value = decode(raw,schema)
    core = value is not None and all(norm(value[k])==norm(gold[k]) for k in schema['required'])
    if value is None:
        state='invalid'
    elif gold[ext] is None:
        state='unsupported_insertion' if ext in value else 'correct_absence'
    elif ext not in value:
        state='grounded_omission'
    else:
        state='exact' if norm(value[ext])==norm(gold[ext]) else 'wrong_value'
    return dict(invalid=state=='invalid', grounded_omission=state=='grounded_omission',
                unsupported_insertion=state=='unsupported_insertion', core_error=not core,
                whole_record_error=not (core and state in ('exact','correct_absence')))


def audit(rows, budgets, min_present=1,min_absent=1):
    if min_present<1 or min_absent<1:
        raise ValueError('Both coverage thresholds must be positive')
    strata=defaultdict(list)
    seen=set()
    for row in rows:
        if row['id'] in seen:
            raise ValueError('Repeated request ID')
        seen.add(row['id'])
        schema=row['contract']
        group=row['contract_id']
        old={**schema, 'properties':{k:schema['properties'][k] for k in schema['required']}}
        ext=verify_contract(old,schema)
        gold=row['gold']
        if gold.keys()!=schema['properties'].keys() or any(not isinstance(gold[k],str) for k in schema['required']) or (gold[ext] is not None and not isinstance(gold[ext],str)):
            raise ValueError('Gold must cover the exact field set; only the optional field can be null')
        strata[group].append((schema,gold[ext] is not None, measure(row['reference_text'],schema,gold,ext),measure(row['candidate_text'],schema,gold,ext)))
    if not strata:
        raise ValueError('Empty input')
    report={}
    for group,data in sorted(strata.items()):
        if any(entry[0]!=data[0][0] for entry in data):
            raise ValueError(f'Schema drift within {group}')
        counts=Counter(supported for _,supported,_,_ in data)
        coverage={'present':counts[True],'absent':counts[False]}
        insuff=[s for s,limit in [('present',min_present),('absent',min_absent)] if coverage[s]<limit]
        metrics={}
        def compute(stratum, rows, metric):
            vals=[(int(a[metric]),int(b[metric])) for _,_,a,b in rows]
            if not vals: return
            n=len(vals); old=sum(a for a,_ in vals); new=sum(b for _,b in vals)
            review=Fraction(100*(new-old),n)
            budget=Fraction(str(budgets[metric]))
            key=f'{stratum}:{metric}'
            metrics[key]=dict(n=n,reference=old,candidate=new,increase_pp=float(review),
                              adverse=sum(a<b for a,b in vals),improved=sum(a>b for a,b in vals),
                              budget_pp=float(budget),over_budget=review>budget)
        for is_present in (True,False):
            name='present' if is_present else 'absent'
            subset=[row for row in data if row[1]==is_present]
            for metric in ('invalid','core_error','whole_record_error',
                           'grounded_omission' if is_present else 'unsupported_insertion'):
                compute(name,subset,metric)
        report[group]=dict(counts=coverage,coverage_gaps=insuff,metrics=metrics,
                           policy_pass=not insuff and not any(m['over_budget'] for m in metrics.values()))
    return dict(policy_pass=all(group['policy_pass'] for group in report.values()),contracts=report)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pairs',type=Path)
    ap.add_argument('--min-present',type=int,default=1)
    ap.add_argument('--min-absent',type=int,default=1)
    for name in ('grounded_omission','unsupported_insertion','invalid','core_error','whole_record_error'):
        ap.add_argument('--'+name.replace('_','-')+'-budget-pp',type=Fraction,default=Fraction(0))
    args=ap.parse_args()
    budgets={k.removesuffix('_budget_pp'):v for k,v in vars(args).items() if k.endswith('_budget_pp')}
    if any(v<0 or v>100 for v in budgets.values()):
        ap.error('Budgets must be within 0 to 100 pp')
    result=audit(map(json.loads,args.pairs.read_bytes().splitlines()),budgets,args.min_present,args.min_absent)
    print(json.dumps(result,indent=2))
    return 0 if result['policy_pass'] else 2

if __name__=='__main__':
    raise SystemExit(main())
