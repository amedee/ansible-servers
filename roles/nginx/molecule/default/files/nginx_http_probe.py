"""Send one HTTP request to the local Nginx server and print its response."""

from __future__ import annotations

import argparse
import socket
import sys


def main() -> None:
    """Send the requested HTTP probe and write its response to stdout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--user-agent", required=True)
    parser.add_argument("--path", required=True)
    args = parser.parse_args()

    request = (
        f"GET {args.path} HTTP/1.1\r\nHost: {args.host}\r\nUser-Agent: {args.user_agent}\r\nConnection: close\r\n\r\n"
    )

    with socket.create_connection(("127.0.0.1", 80), timeout=5) as connection:
        connection.sendall(request.encode())
        response = connection.recv(4096)

    sys.stdout.write(response.decode("iso-8859-1"))


if __name__ == "__main__":
    main()
