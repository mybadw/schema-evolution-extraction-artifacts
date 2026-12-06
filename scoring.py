"""Scoring helpers for closed flat objects with string values."""

import json


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate key {key}')
        result[key] = value
    return result


def decode(value, schema):
    try:
        obj = json.loads(value, object_pairs_hook=unique_object)
    except ValueError:
        return None
    if not isinstance(obj, dict) or not set(schema['required']) <= obj.keys() <= schema['properties'].keys():
        return None
    if not all(isinstance(v,str) for v in obj.values()):
        return None
    return obj


def norm(s):
    return ' '.join(s.casefold().split()) if s is not None else None
