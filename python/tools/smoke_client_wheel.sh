#!/usr/bin/env bash
# Install a built databurst-cli wheel into a fresh venv, away from the checkout, and run it.
# Usage: python/tools/smoke_client_wheel.sh <wheel> <python version> <expected package version>
set -euo pipefail

wheel=$(realpath "$1")
python_version=$2
expected=$3
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

python3 -c 'import sys, zipfile; print("\n".join(zipfile.ZipFile(sys.argv[1]).namelist()))' "$wheel" >"$work/listing"
for file in databurst_cli/skill/SKILL.md databurst_cli/skill/references/commands.md databurst_cli/skill/references/errors.md licenses/LICENSE; do
  # The path itself, or the path under a folder such as the .dist-info one.
  awk -v f="$file" '$0 == f || substr($0, length($0) - length(f)) == "/" f { found = 1 } END { exit !found }' \
    "$work/listing" || {
    echo "the wheel does not hold $file" >&2
    exit 1
  }
done

cd "$work"
uv venv --quiet --python "$python_version" venv
uv pip install --quiet --python venv/bin/python "$wheel"
databurst=$work/venv/bin/databurst

"$databurst" --help >/dev/null
# Read once: grep -q under pipefail could end the CLI with SIGPIPE mid-write.
version=$("$databurst" --version)
grep -qF "databurst $expected " <<<"$version" || {
  echo "the wheel reports $version, expected $expected" >&2
  exit 1
}
grep -qxF "install: pip install databurst-cli" <<<"$version" || {
  echo "the wheel's --version does not print the install line" >&2
  exit 1
}

mkdir target
(cd target && "$databurst" skill install --target claude --scope project --output json)
for file in SKILL.md references/commands.md references/errors.md; do
  test -s "target/.claude/skills/databurst/$file" || {
    echo "skill install did not write $file" >&2
    exit 1
  }
done
grep -qxF "  databurst-cli-version: \"$expected\"" target/.claude/skills/databurst/SKILL.md || {
  echo "the installed SKILL.md does not record version $expected" >&2
  exit 1
}
echo "smoke test passed: databurst-cli $expected on Python $python_version"
