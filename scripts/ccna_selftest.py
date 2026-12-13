#!/usr/bin/env python3
from __future__ import annotations

import sys
import time

sys.path.insert(0, "/opt/ai-lab")

from lib.gns3_api import GNS3Client, load_env


def main() -> int:
    client = GNS3Client()
    env = load_env()
    project = None

    try:
        project = client.create_project("AI-LAB-SelfTest", auto_close=False)
        pid = project["project_id"]
        compute_id = env["GNS3_COMPUTE_ID"]

        r = client.create_node_from_template(
            pid,
            env["GNS3_IOSV_TEMPLATE_ID"],
            "R1",
            100,
            100,
            compute_id=compute_id,
        )
        s = client.create_node_from_template(
            pid,
            env["GNS3_IOSVL2_TEMPLATE_ID"],
            "SW1",
            400,
            100,
            compute_id=compute_id,
        )
        p = client.create_node_from_template(
            pid,
            env["GNS3_VPCS_TEMPLATE_ID"],
            "PC1",
            700,
            100,
            compute_id=compute_id,
        )

        client.create_link(pid, r["node_id"], 0, s["node_id"], 0)
        client.create_link(pid, s["node_id"], 1, p["node_id"], 0)
        client.start_all(pid)

        time.sleep(35)
        nodes = {n["name"]: n for n in client.nodes(pid)}
        assert all(
            nodes[n]["status"] == "started"
            for n in ("R1", "SW1", "PC1")
        )

        links = client.links(pid)
        assert len(links) == 2
        assert all(not link.get("suspend", False) for link in links)

        client.stop_all(pid)
        client.delete_project(pid)

        print("GNS3 lifecycle self-test: PASS")
        print("  API: project -> template nodes -> links -> start -> stop -> delete")
        return 0

    except Exception as exc:
        print(f"GNS3 lifecycle self-test: FAIL: {exc}", file=sys.stderr)
        if project:
            pid = project["project_id"]
            try:
                client.stop_all(pid)
            except Exception:
                pass
            try:
                client.delete_project(pid)
            except Exception:
                pass
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
