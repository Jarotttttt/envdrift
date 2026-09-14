import re
import json
from typing import Dict, Any, Tuple, Optional

TYPE_INT = "integer"
TYPE_FLOAT = "float"
TYPE_BOOL = "boolean"
TYPE_JSON = "json"
TYPE_STRING = "string"
TYPE_EMPTY = "empty"


def parse_env(content: str) -> Dict[str, str]:
    result = {}
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            val = val[1:-1]
        else:
            if " #" in val:
                val = val.split(" #", 1)[0].strip()
        result[key] = val
    return result


def infer_type(val: str) -> str:
    if val == "":
        return TYPE_EMPTY
    if val.lower() in ["true", "false", "yes", "no"]:
        return TYPE_BOOL
    try:
        int(val)
        return TYPE_INT
    except ValueError:
        pass
    try:
        float(val)
        return TYPE_FLOAT
    except ValueError:
        pass
    if (val.startswith("{") and val.endswith("}")) or (val.startswith("[") and val.endswith("]")):
        try:
            json.loads(val)
            return TYPE_JSON
        except Exception:
            pass
    return TYPE_STRING


def compare_envs(
    base_env: Dict[str, str],
    target_env: Dict[str, str],
    check_types: bool = False,
    check_empty: bool = False
) -> Dict[str, Any]:
    base_keys = set(base_env.keys())
    target_keys = set(target_env.keys())

    missing_in_target = sorted(list(base_keys - target_keys))
    extra_in_target = sorted(list(target_keys - base_keys))
    common_keys = sorted(list(base_keys & target_keys))

    type_mismatches = {}
    if check_types:
        for key in common_keys:
            base_val = base_env[key]
            target_val = target_env[key]
            if base_val == "" or target_val == "":
                continue
            t_base = infer_type(base_val)
            t_target = infer_type(target_val)
            if t_base != t_target:
                type_mismatches[key] = {"base_type": t_base, "target_type": t_target}

    empty_values = []
    if check_empty:
        for key in common_keys:
            if base_env[key] != "" and target_env[key] == "":
                empty_values.append(key)

    has_drift = bool(missing_in_target or extra_in_target or type_mismatches or empty_values)

    return {
        "has_drift": has_drift,
        "missing": missing_in_target,
        "extra": extra_in_target,
        "type_mismatches": type_mismatches,
        "empty": empty_values
    }


def format_text_report(drift: Dict[str, Any], base_name: str, target_name: str) -> str:
    lines = []
    lines.append(f"Comparing: {base_name} (base) <-> {target_name} (target)")
    lines.append("=" * 60)

    if not drift["has_drift"]:
        lines.append("OK: No configuration drift detected.")
        return "\n".join(lines)

    if drift["missing"]:
        lines.append(f"\n[!] Missing keys in {target_name} ({len(drift['missing'])}):")
        for k in drift["missing"]:
            lines.append(f"  - {k}")

    if drift["extra"]:
        lines.append(f"\n[+] Extra keys in {target_name} ({len(drift['extra'])}):")
        for k in drift["extra"]:
            lines.append(f"  + {k}")

    if drift.get("type_mismatches"):
        lines.append(f"\n[?] Type mismatches ({len(drift['type_mismatches'])}):")
        for k, v in drift["type_mismatches"].items():
            lines.append(f"  * {k}: base={v['base_type']} vs target={v['target_type']}")

    if drift.get("empty"):
        lines.append(f"\n[#] Empty values in target ({len(drift['empty'])}):")
        for k in drift["empty"]:
            lines.append(f"  ? {k} is blank in {target_name}")

    lines.append("\nAudit failed: Drift identified.")
    return "\n".join(lines)
