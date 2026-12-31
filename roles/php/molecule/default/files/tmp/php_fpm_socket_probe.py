"""Verify that a Unix-domain socket accepts a connection."""

from __future__ import annotations

import argparse
import socket


def main() -> None:
    """Connect to the configured socket and return on success."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    args = parser.parse_args()

    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.connect(args.socket)


if __name__ == "__main__":
    main()
