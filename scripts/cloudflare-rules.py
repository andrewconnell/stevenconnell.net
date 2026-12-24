#!/usr/bin/env python3
"""Create or update this repo's Cloudflare rules.

Usage: CLOUDFLARE_API_TOKEN=... scripts/cloudflare-rules.py [--apply]

Without --apply it only prints what would change. It finds its own rules by
`ref` and never touches any other rule. The token needs, on the four zones:
Zone Read, Single Redirect Edit and Transform Rules Edit.
"""
import json
import os
import sys
import urllib.error
import urllib.request

API = os.environ.get("CLOUDFLARE_API", "https://api.cloudflare.com/client/v4")
SITE = "stevenconnell.net"
HTML = 'any(http.request.headers["accept"][*] contains "text/html")'
MARKDOWN = 'any(http.request.headers["accept"][*] contains "text/markdown")'


def set_header(value, operation="set"):
    return {"operation": operation, "value": value}


def redirect(zone):
    return (zone, "http_request_dynamic_redirect", {
        "ref": "redirect_to_stevenconnell_net",
        "description": f"Send every address to the {SITE} home page",
        "expression": f'(http.host in {{"{zone}" "www.{zone}"}})',
        "action": "redirect",
        "action_parameters": {"from_value": {
            "status_code": 301,
            "target_url": {"value": f"https://{SITE}/"},
            "preserve_query_string": False,
        }},
    })


RULES = [
    *(redirect(f"bystevenconnell.{tld}") for tld in ("com", "net", "design")),
    # A page's address ends in a slash, and its Markdown version is the
    # index.md beside it. The rewrite runs before the cache, so the two
    # versions are cached under different addresses.
    (SITE, "http_request_transform", {
        "ref": "markdown_for_agents",
        "description": "Serve index.md to clients that ask for Markdown and not HTML",
        "expression": f'(http.host eq "{SITE}" and ends_with(http.request.uri.path, "/")'
                      f" and {MARKDOWN} and not {HTML})",
        "action": "rewrite",
        "action_parameters": {"uri": {"path": {
            "expression": 'concat(http.request.uri.path, "index.md")',
        }}},
    }),
    (SITE, "http_response_headers_transform", {
        "ref": "vary_on_accept",
        "description": "Tell caches that a page has an HTML and a Markdown version",
        "expression": f'(http.host eq "{SITE}" and (ends_with(http.request.uri.path, "/")'
                      ' or ends_with(http.request.uri.path, "/index.md")))',
        "action": "rewrite",
        "action_parameters": {"headers": {"Vary": set_header("Accept, Accept-Encoding")}},
    }),
    (SITE, "http_response_headers_transform", {
        "ref": "home_link_header",
        "description": "Point agents from the home page to llms.txt",
        "expression": f'(http.host eq "{SITE}" and http.request.uri.path in {{"/" "/index.md"}})',
        "action": "rewrite",
        "action_parameters": {"headers": {"Link": set_header(
            f'<https://{SITE}/llms.txt>; rel="describedby"; type="text/plain", '
            f'<https://{SITE}/llms-full.txt>; rel="alternate"; type="text/plain"', "add")}},
    }),
]


def call(method, path, body=None):
    request = urllib.request.Request(
        API + path,
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)["result"]
    except urllib.error.HTTPError as error:
        # A phase with no rules yet has no entry point ruleset.
        if method == "GET" and error.code == 404:
            return None
        sys.exit(f"{method} {path}: {error.code} {error.read().decode()[:500]}")


def contains(live, wanted):
    """Whether `live` has everything in `wanted`; Cloudflare adds fields."""
    if isinstance(wanted, dict):
        return isinstance(live, dict) and all(
            contains(live.get(key), value) for key, value in wanted.items())
    # Cloudflare may leave out a setting that is off.
    return live == wanted or (wanted is False and live is None)


def main():
    apply = sys.argv[1:] == ["--apply"]
    if sys.argv[1:] and not apply:
        sys.exit(__doc__)
    if not os.environ.get("CLOUDFLARE_API_TOKEN"):
        sys.exit("Set CLOUDFLARE_API_TOKEN.")

    zones = {}
    for zone in dict.fromkeys(zone for zone, _, _ in RULES):
        found = call("GET", f"/zones?name={zone}")
        if not found:
            sys.exit(f"The token cannot see the zone {zone}.")
        zones[zone] = found[0]["id"]

    pending = 0
    for zone, phase, rule in RULES:
        base = f"/zones/{zones[zone]}/rulesets"
        ruleset = call("GET", f"{base}/phases/{phase}/entrypoint")
        live = next((r for r in (ruleset or {}).get("rules", []) if r.get("ref") == rule["ref"]), None)
        if live and live.get("enabled", True) and contains(live, rule):
            print(f"ok      {zone}: {rule['description']}")
            continue
        pending += 1
        verb = "update" if live else "create"
        print(f"{verb}  {zone}: {rule['description']}")
        if not apply:
            continue
        wanted = {**rule, "enabled": True}
        if live:
            call("PATCH", f"{base}/{ruleset['id']}/rules/{live['id']}", wanted)
        elif ruleset:
            call("POST", f"{base}/{ruleset['id']}/rules", wanted)
        else:
            call("POST", base, {"name": "default", "kind": "zone", "phase": phase, "rules": [wanted]})

    if pending:
        print(f"{pending} applied." if apply else f"{pending} to change. Run again with --apply.")


main()
