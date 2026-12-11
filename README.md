# Python Rainwave Client

This is a Python client library for [Rainwave][a]. Documentation is available at
[https://python-rainwave-client.subtlecoolness.com/][b].

[a]: https://rainwave.cc/api4/
[b]: https://python-rainwave-client.subtlecoolness.com/

## Requirements

This library requires no dependencies outside the Python standard library.

## Installation

Install with `pip`:

    pip install python-rainwave-client

## Tests

Run the offline suite from the project root. It uses local Rainwave API fixtures
and requires no credentials.

    uv run -m unittest discover -s tests

To run the read-only live checks, set `RW_USER_ID` and `RW_KEY` for your
Rainwave account and explicitly select the live module.

    uv run -m unittest tests.live_api
