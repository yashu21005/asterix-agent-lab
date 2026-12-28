import json
import os
import re

import requests

# The NC endpoint enforces "timeout"; the CC endpoint (:19002) ignores it for
# immediate queries (see NOTES.md), so an agent-facing client defaults to the NC.
URL = os.environ.get("ASTERIX_URL", "http://localhost:19004/query/service")


class AsterixError(Exception):
    """Raised when AsterixDB returns a non-success status."""

    def __init__(self, code, msg):
        super().__init__(f"{code}: {msg}")
        self.code = code
        self.msg = msg or ""
        # The server always sends code 1; the real code (e.g. ASX0044,
        # HYR0034) is only at the start of the message text.
        m = re.match(r"([A-Z]{3}\d{4})", self.msg)
        self.error_code = m.group(1) if m else None


def run_query(statement, *, args=None, timeout="10s", readonly=True,
              max_rows=100, max_warnings=10):
    # the request parameters
    form = {
        "statement": statement,
        "timeout": timeout,
        "readonly": "true" if readonly else "false",
        "max-warnings": str(max_warnings),
    }
    # optional positional parameters ($1, $2, ...)
    if args is not None:
        form["args"] = json.dumps(args)
    # send the request and parse the JSON reply
    resp = requests.post(URL, data=form, timeout=60)
    body = resp.json()
    # turn a failed query into a Python exception
    if body.get("status") != "success":
        err = body.get("errors", [{}])[0]
        raise AsterixError(err.get("code"), err.get("msg"))
    # cap the number of rows
    rows = body.get("results", [])
    truncated = len(rows) > max_rows
    rows = rows[:max_rows]
    # return what a caller (later, an AI agent) needs
    return {
        "status": body["status"],
        "rows": rows,
        "truncated": truncated,
        "warnings": body.get("warnings", []),
        "elapsed": body.get("metrics", {}).get("elapsedTime"),
    }


if __name__ == "__main__":
    print(run_query("SELECT VALUE COUNT(*) FROM TinySocial.FacebookUsers;"))
