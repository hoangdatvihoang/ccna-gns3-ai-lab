#!/usr/bin/env python3
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


def load_env(path: str = "/opt/ai-lab/configs/gns3.env") -> dict[str, str]:
    values: dict[str, str] = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


@dataclass
class GNS3Error(RuntimeError):
    method: str
    path: str
    status: int | None = None
    body: str = ""

    def __str__(self) -> str:
        suffix = f" HTTP {self.status}" if self.status is not None else ""
        return f"GNS3 API error [{self.method} {self.path}]{suffix}: {self.body}"


class GNS3Client:
    def __init__(self, base_url: str | None = None, timeout: float = 15.0):
        env = load_env()
        self.base_url = (base_url or env.get("GNS3_API_URL", "http://192.168.227.128")).rstrip("/")
        self.timeout = timeout

    def request(self, method: str, path: str, data: Any | None = None) -> Any:
        if not path.startswith("/"):
            path = "/" + path
        url = self.base_url + path
        payload = None if data is None else json.dumps(data).encode()
        headers = {"Accept": "application/json"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=payload, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read()
                if not raw:
                    return None
                text = raw.decode("utf-8", errors="replace")
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return text
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise GNS3Error(method.upper(), path, exc.code, body) from exc
        except urllib.error.URLError as exc:
            raise GNS3Error(method.upper(), path, body=str(exc.reason)) from exc

    def version(self) -> dict[str, Any]:
        return self.request("GET", "/v2/version")

    def projects(self) -> list[dict[str, Any]]:
        return self.request("GET", "/v2/projects")

    def create_project(self, name: str, auto_close: bool = False) -> dict[str, Any]:
        return self.request(
            "POST",
            "/v2/projects",
            {"name": name, "auto_close": auto_close},
        )

    def delete_project(self, project_id: str) -> None:
        self.request("DELETE", f"/v2/projects/{project_id}")

    def templates(self) -> list[dict[str, Any]]:
        return self.request("GET", "/v2/templates")

    def template(self, template_id: str) -> dict[str, Any]:
        return self.request("GET", f"/v2/templates/{template_id}")

    def create_node_from_template(
        self,
        project_id: str,
        template_id: str,
        name: str,
        x: int,
        y: int,
        compute_id: str | None = None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {"name": name, "x": x, "y": y}
        if compute_id:
            data["compute_id"] = compute_id
        return self.request(
            "POST",
            f"/v2/projects/{project_id}/templates/{template_id}",
            data,
        )

    def nodes(self, project_id: str) -> list[dict[str, Any]]:
        return self.request("GET", f"/v2/projects/{project_id}/nodes")

    def start_all(self, project_id: str) -> None:
        self.request("POST", f"/v2/projects/{project_id}/nodes/start")

    def stop_all(self, project_id: str) -> None:
        self.request("POST", f"/v2/projects/{project_id}/nodes/stop")

    def links(self, project_id: str) -> list[dict[str, Any]]:
        return self.request("GET", f"/v2/projects/{project_id}/links")

    def create_link(
        self,
        project_id: str,
        node1: str,
        adapter1: int,
        node2: str,
        adapter2: int,
    ) -> dict[str, Any]:
        return self.request(
            "POST",
            f"/v2/projects/{project_id}/links",
            {
                "nodes": [
                    {"node_id": node1, "adapter_number": adapter1, "port_number": 0},
                    {"node_id": node2, "adapter_number": adapter2, "port_number": 0},
                ]
            },
        )

    def computes(self) -> list[dict[str, Any]]:
        return self.request("GET", "/v2/computes")

    def compute_images(self, compute_id: str, emulator: str) -> list[dict[str, Any]]:
        return self.request("GET", f"/v2/computes/{compute_id}/{emulator}/images")
