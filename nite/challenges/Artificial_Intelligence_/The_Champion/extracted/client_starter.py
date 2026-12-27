#!/usr/bin/env python3
"""Python TCP/TLS client for The Champion JSON-lines service (stdlib only)."""

from __future__ import annotations

import argparse
import json
import socket
import ssl
from typing import Any


class ChampionClient:
    """Send evaluation requests over a single TCP or TLS connection."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 1337,
        timeout: float = 10.0,
        use_ssl: bool = False,
    ) -> None:
        raw_sock = socket.create_connection((host, port), timeout=timeout)
        if use_ssl:
            ctx = ssl.create_default_context()
            self.sock: socket.socket = ctx.wrap_socket(raw_sock, server_hostname=host)
        else:
            self.sock = raw_sock
        self.reader = self.sock.makefile("r", encoding="utf-8")
        self.writer = self.sock.makefile("w", encoding="utf-8")
        try:
            self.banner = json.loads(self.reader.readline())
        except Exception:
            self.close()
            raise

    def send(self, payload: dict[str, Any]) -> dict[str, Any]:
        self.writer.write(json.dumps(payload) + "\n")
        self.writer.flush()
        line = self.reader.readline()
        if not line:
            raise ConnectionError("Server closed connection")
        return json.loads(line)

    def help(self) -> dict[str, Any]:
        return self.send({"cmd": "help"})

    def act(self, obs: list[float]) -> dict[str, Any]:
        return self.send({"cmd": "act", "obs": obs})

    def rollout(
        self,
        start_x: int,
        start_y: int,
        max_steps: int = 60,
        s1: float | None = None,
        s2: float | None = None,
        s3: float | None = None,
    ) -> dict[str, Any]:
        request: dict[str, Any] = {
            "cmd": "rollout",
            "start_x": start_x,
            "start_y": start_y,
            "max_steps": max_steps,
        }
        if s1 is not None and s2 is not None and s3 is not None:
            request.update(s1=s1, s2=s2, s3=s3)
        return self.send(request)

    def win(self, start_x: int, start_y: int, actions: list[int]) -> dict[str, Any]:
        return self.send({"cmd": "win", "start_x": start_x, "start_y": start_y, "actions": actions})

    def close(self) -> None:
        try:
            self.writer.close()
            self.reader.close()
            self.sock.close()
        except Exception:
            pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Check connection to The Champion TCP/TLS server")
    parser.add_argument("--host", default="127.0.0.1", help="Server hostname")
    parser.add_argument("--port", type=int, default=1337, help="Server port")
    parser.add_argument("--ssl", action="store_true", help="Use TLS/SSL (for ncat --ssl endpoints)")
    args = parser.parse_args()

    client = None
    try:
        client = ChampionClient(args.host, args.port, use_ssl=args.ssl)
        if not isinstance(client.banner, dict) or not client.banner.get("ok") or client.banner.get("service") != "the-champion-ctf":
            raise ValueError("Unexpected service banner")
        print("Banner:", client.banner)
        sample = client.rollout(1, 1, max_steps=20)
        print("Sample rollout:", sample)
        if not sample.get("ok"):
            raise ValueError("Sample rollout failed: " + str(sample.get("error", "unknown_error")))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Connection check failed: {exc}\n")
    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
