"""Compare the npm lockfile problems in two checkouts without installing packages."""
import argparse
import json
from pathlib import Path
import subprocess


def problems(checkout):
    checkout = checkout.resolve()
    if not (checkout / "package-lock.json").is_file():
        raise ValueError(f"Missing package-lock.json in {checkout}")
    result = subprocess.run(
        ["npm", "ls", "--all", "--package-lock-only", "--legacy-peer-deps=false",
         "--include=dev", "--include=optional", "--include=peer", "--json"],
        cwd=checkout, capture_output=True, text=True,
    )
    try:
        tree = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"npm ls failed in {checkout}: {result.stderr.strip()}") from error
    issues = tree.get("problems", [])
    if result.returncode and (not issues or tree.get("error", {}).get("code") != "ELSPROBLEMS"):
        raise RuntimeError(f"npm ls failed in {checkout}: {result.stderr.strip()}")
    return {message.replace(str(checkout) + "/", "") for message in issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    before = problems(args.base)
    after = problems(args.candidate)
    added = sorted(after - before)
    print(f"Base {len(before)}, candidate {len(after)}, added {len(added)}, resolved {len(before - after)}")
    for message in added:
        print(f"+ {message}")
    for message in sorted(before - after):
        print(f"- {message}")
    return int(bool(added))


if __name__ == "__main__":
    raise SystemExit(main())
