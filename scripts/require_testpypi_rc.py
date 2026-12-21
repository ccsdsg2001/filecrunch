# SPDX-License-Identifier: AGPL-3.0-only
# SPDX-FileCopyrightText: 2026 Ricardo M. P. da Silva
#
# This file is part of FileCrunch.
# See the LICENSE file for the full license details.

"""
Used by the PyPI publish workflow as a release gate.

Verify that a final release has a matching release candidate (rc) version published on TestPyPI.

The script fetches the package JSON metadata on TestPyPI, checks the `releases` mapping
for version `<final_version>rcN`, and exits 0 when at least one matching RC exists
or exits 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

INDEX_URL = "https://test.pypi.org"
PACKAGE = "filecrunch"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        required=True,
        help="Version or tag, with or without leading v",
    )
    return parser.parse_args(argv)


def fetch_json(url: str) -> dict[str, object]:
    """Fetch JSON metadata from an index."""
    with urllib.request.urlopen(url, timeout=30) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError(f"Bad response from {url}: expected a JSON object")
    return data


def find_rc_versions(releases: dict[str, object], version: str) -> list[str]:
    """Return TestPyPI releases matching VERSIONrcN."""
    pattern = re.compile(rf"^{re.escape(version)}rc\d+$")
    return sorted(name for name in releases if pattern.fullmatch(name))


def main(argv: list[str] | None = None) -> int:
    """Check TestPyPI for a matching RC release."""
    args = parse_args(argv)
    url = f"{INDEX_URL.rstrip('/')}/pypi/{PACKAGE}/json"

    version = args.version.removeprefix("v")

    try:
        data = fetch_json(url)
        releases = data.get("releases", {})
        if not isinstance(releases, dict):
            raise ValueError("metadata field 'releases' is not a dictionary")
        matches = find_rc_versions(releases, version)
    except (OSError, ValueError) as exc:
        print(f"ERROR: failed to query TestPyPI for {PACKAGE}: {exc}", file=sys.stderr)
        return 1

    if not matches:
        print(
            f"ERROR: no matching TestPyPI RC found for {PACKAGE} {version}. "
            f"Publish and inspect a matching RC (e.g. {version}rc1) on TestPyPI first.",
            file=sys.stderr,
        )
        return 1

    print("Found matching TestPyPI RC(s): " + ", ".join(matches))
    return 0


if __name__ == "__main__":
    sys.exit(main())
