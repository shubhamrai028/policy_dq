"""MCP client — fetches a RuleSet from a remote HTTP endpoint using urllib."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from policy_dq import PolicyDQError
from policy_dq.models import RuleSet
from policy_dq.rules.loader import load_rule_set_from_dict


def fetch_rule_set(
    server_url: str,
    policy_name: str,
    timeout: int = 10,
) -> RuleSet:
    """GET {server_url}/policies/{policy_name} and return a RuleSet.

    Raises:
        PolicyDQError: On connection error, timeout, HTTP error, or invalid payload.
    """
    url = f"{server_url.rstrip('/')}/policies/{policy_name}"
    request = urllib.request.Request(url, headers={"Accept": "application/json"})

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise PolicyDQError(
                    f"MCP server returned HTTP {response.status} for '{url}'."
                )
            body = response.read().decode("utf-8")

    except urllib.error.HTTPError as exc:
        raise PolicyDQError(
            f"MCP server returned HTTP {exc.code} for '{url}': {exc.reason}."
        ) from exc

    except urllib.error.URLError as exc:
        raise PolicyDQError(
            f"Cannot reach MCP server at '{url}': {exc.reason}."
        ) from exc

    # Parse JSON
    if not body.strip():
        raise PolicyDQError(f"MCP server at '{url}' returned empty response.")

    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        raise PolicyDQError(
            f"MCP server at '{url}' returned invalid JSON: {exc}."
        ) from exc

    return load_rule_set_from_dict(data, source=f"mcp:{policy_name}")