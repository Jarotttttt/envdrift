import sys
import argparse
import json
from core import parse_env, compare_envs, format_text_report


def main():
    parser = argparse.ArgumentParser(
        prog="envdrift",
        description="Detect drift, missing variables, and type inconsistencies across environment files."
    )
    parser.add_argument("base", help="Base environment file path (e.g. .env.example)")
    parser.add_argument("target", help="Target environment file path to audit (e.g. .env)")
    parser.add_argument("--check-types", action="store_true", help="Detect inferred type discrepancies")
    parser.add_argument("--check-empty", action="store_true", help="Flag variables blank in target but set in base")
    parser.add_argument("--strict", action="store_true", help="Return exit code 1 on any drift")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format (default: text)")

    args = parser.parse_args()

    try:
        with open(args.base, "r", encoding="utf-8") as f:
            base_content = f.read()
    except Exception as e:
        sys.stderr.write(f"Error reading base file '{args.base}': {e}\n")
        sys.exit(2)

    try:
        with open(args.target, "r", encoding="utf-8") as f:
            target_content = f.read()
    except Exception as e:
        sys.stderr.write(f"Error reading target file '{args.target}': {e}\n")
        sys.exit(2)

    base_env = parse_env(base_content)
    target_env = parse_env(target_content)

    drift = compare_envs(
        base_env=base_env,
        target_env=target_env,
        check_types=args.check_types,
        check_empty=args.check_empty
    )

    if args.format == "json":
        print(json.dumps(drift, indent=2))
    else:
        print(format_text_report(drift, args.base, args.target))

    if args.strict and drift["has_drift"]:
        sys.exit(1)
    elif drift["missing"]:
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
