"""Minimal JSON Schema (draft 2020-12 subset) used by the engine loader.

Supports: type, enum, const, pattern, minLength, maxLength, minimum, maximum, exclusiveMinimum,
exclusiveMaximum, items, minItems, maxItems, required, properties, additionalProperties (bool or schema).
Covers every keyword used in data/schemas/ and config/game_config.schema.json.
"""
import re

_PY = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}


def errors(inst, sch, path="$"):
    errs = []
    t = sch.get("type")
    types = t if isinstance(t, list) else ([t] if t else [])
    if types and not any(isinstance(inst, _PY[x]) and not (x in ("integer", "number") and isinstance(inst, bool)) for x in types):
        return [f"{path}: expected {types}, got {type(inst).__name__}"]
    if "const" in sch and inst != sch["const"]:
        errs.append(f"{path}: must equal {sch['const']!r}")
    if "enum" in sch and inst not in sch["enum"]:
        errs.append(f"{path}: {inst!r} not in {sch['enum']}")
    if isinstance(inst, str):
        if "pattern" in sch and not re.search(sch["pattern"], inst):
            errs.append(f"{path}: {inst!r} does not match {sch['pattern']}")
        if len(inst) < sch.get("minLength", 0):
            errs.append(f"{path}: shorter than {sch['minLength']}")
        if "maxLength" in sch and len(inst) > sch["maxLength"]:
            errs.append(f"{path}: longer than {sch['maxLength']}")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in sch and inst < sch["minimum"]:
            errs.append(f"{path}: {inst} < minimum {sch['minimum']}")
        if "maximum" in sch and inst > sch["maximum"]:
            errs.append(f"{path}: {inst} > maximum {sch['maximum']}")
        if "exclusiveMinimum" in sch and inst <= sch["exclusiveMinimum"]:
            errs.append(f"{path}: {inst} <= exclusiveMinimum {sch['exclusiveMinimum']}")
        if "exclusiveMaximum" in sch and inst >= sch["exclusiveMaximum"]:
            errs.append(f"{path}: {inst} >= exclusiveMaximum {sch['exclusiveMaximum']}")
    if isinstance(inst, list):
        if len(inst) < sch.get("minItems", 0):
            errs.append(f"{path}: fewer than {sch['minItems']} items")
        if "maxItems" in sch and len(inst) > sch["maxItems"]:
            errs.append(f"{path}: more than {sch['maxItems']} items")
        if "items" in sch:
            for i, x in enumerate(inst):
                errs += errors(x, sch["items"], f"{path}[{i}]")
    if isinstance(inst, dict):
        for k in sch.get("required", []):
            if k not in inst:
                errs.append(f"{path}: missing {k}")
        props = sch.get("properties", {})
        ap = sch.get("additionalProperties", True)
        for k, v in inst.items():
            if k in props:
                errs += errors(v, props[k], f"{path}.{k}")
            elif ap is False:
                errs.append(f"{path}: unexpected field {k!r}")
            elif isinstance(ap, dict):
                errs += errors(v, ap, f"{path}.{k}")
    return errs
