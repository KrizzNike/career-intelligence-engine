"""Simple HTTP entrypoint for the frontend-ready backend without extra dependencies."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from src.app.services import candidate_guidance, candidate_snapshot, list_candidates


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json({"status": "ok"})
            return
        if parsed.path == "/api/candidates":
            rows = list_candidates()
            payload = [{"id": candidate_id, "name": name, "role": role} for candidate_id, name, role in rows]
            self._send_json(payload)
            return
        if parsed.path.startswith("/api/candidates/"):
            candidate_id = int(parsed.path.split("/")[-1])
            try:
                snapshot = candidate_snapshot(candidate_id)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=404)
                return
            guidance = candidate_guidance(snapshot)
            payload = {
                "id": snapshot.candidate_id,
                "name": snapshot.name,
                "role": snapshot.role,
                "readiness": snapshot.readiness,
                "components": snapshot.components,
                "skills": sorted(snapshot.skills),
                "market_skills": snapshot.market_skills,
                "guidance": {
                    "summary": guidance.summary,
                    "next_steps": guidance.next_steps,
                    "provider": guidance.provider,
                },
            }
            self._send_json(payload)
            return
        self._send_json({"error": "not found"}, status=404)

    def _send_json(self, payload: object, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A003
        return


def run(host: str = "0.0.0.0", port: int = 8000) -> None:
    HTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    run()
