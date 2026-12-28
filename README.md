# asterix-agent-lab

I'm exploring how an AI agent could safely query Apache AsterixDB. This repo is where I
try things out against a local cluster before building anything bigger.

## What's in here
- `client.py`: a small Python wrapper around AsterixDB's `/query/service` endpoint.
  Queries are read-only by default, have a timeout, can take `$1`-style parameters, and
  return at most `max_rows` rows. Errors come back with the real code (like `ASX0044`).
- `test_client.py`: 12 tests that run against the TinySocial sample data.
- `setup/tinysocial.sqlpp`: the script I use to create and load that data.
- `NOTES.md`: things that surprised me along the way.

## Two things I found
- The `code` field in error responses is always `1`. The actual error code is only in the
  message text, so the client pulls it out from there.
- `timeout` works on the NC endpoint (port 19004) but is ignored on the CC endpoint
  (port 19002) for normal queries. A query with `timeout=1ms` ran for about 25 seconds.
  That's why the client uses 19004 by default. I still need to ask on the dev list
  whether this is intended.

## Running it
1. Build AsterixDB and start the sample cluster (`opt/local/bin/start-sample-cluster.sh`).
2. Load the data with `setup/tinysocial.sqlpp` (fix the file paths for your machine first).
3. Set up Python:
   `python3 -m venv .venv && . .venv/bin/activate && pip install requests pytest`
   On Ubuntu with Python 3.14 I first had to run `sudo apt install python3.14-venv`.
4. Run `pytest -q`.

To point the client somewhere else, set `ASTERIX_URL`.

## AI assistance
I used an AI assistant while writing parts of this code. I've gone through every line
and can explain what it does and why.
