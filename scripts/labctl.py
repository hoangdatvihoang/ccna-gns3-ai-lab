#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys

sys.path.insert(0, "/opt/ai-lab")

from lib.gns3_api import GNS3Client, GNS3Error, load_env


def template_id(key: str) -> str:
    env = load_env()
    return {
        "router": env["GNS3_IOSV_TEMPLATE_ID"],
        "switch": env["GNS3_IOSVL2_TEMPLATE_ID"],
        "vpcs": env["GNS3_VPCS_TEMPLATE_ID"],
        "windows7": env["GNS3_WINDOWS7_TEMPLATE_ID"],
        "pc": env["GNS3_LINUXCORE_TEMPLATE_ID"],
    }[key]


def add_node(client: GNS3Client, project_id: str, key: str,
             name: str, x: int, y: int) -> None:
    env = load_env()
    template = client.template(template_id(key))
    print(client.create_node_from_template(
        project_id,
        template["template_id"],
        name,
        x,
        y,
        compute_id=env["GNS3_COMPUTE_ID"],
    ))


def main() -> int:
    parser = argparse.ArgumentParser(description="AI-LAB GNS3 automation")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("version")
    sub.add_parser("templates")
    sub.add_parser("computes")
    sub.add_parser("projects")

    p = sub.add_parser("create-project")
    p.add_argument("name")

    p = sub.add_parser("delete-project")
    p.add_argument("project_id")

    p = sub.add_parser("nodes")
    p.add_argument("project_id")

    for command, kind in (
        ("add-router", "router"),
        ("add-switch", "switch"),
        ("add-vpcs", "vpcs"),
        ("add-windows7", "windows7"),
        ("add-pc", "pc"),
    ):
        p = sub.add_parser(command)
        p.add_argument("project_id")
        p.add_argument("name")
        p.add_argument("x", type=int)
        p.add_argument("y", type=int)
        p.set_defaults(kind=kind)

    p = sub.add_parser("link")
    p.add_argument("project_id")
    p.add_argument("node1")
    p.add_argument("adapter1", type=int)
    p.add_argument("node2")
    p.add_argument("adapter2", type=int)

    p = sub.add_parser("start")
    p.add_argument("project_id")

    p = sub.add_parser("stop")
    p.add_argument("project_id")

    args = parser.parse_args()
    client = GNS3Client()

    try:
        if args.cmd == "version":
            print(client.version())
        elif args.cmd == "templates":
            for t in client.templates():
                print(
                    f"{t['template_id']}	{t['name']}	"
                    f"{t['template_type']}"
                )
        elif args.cmd == "computes":
            for c in client.computes():
                print(
                    f"{c['compute_id']}	{c['name']}	"
                    f"{c['host']}:{c['port']}	"
                    f"connected={c.get('connected')}"
                )
        elif args.cmd == "projects":
            for p in client.projects():
                print(
                    f"{p['project_id']}	{p['name']}	"
                    f"{p['status']}	{p['path']}"
                )
        elif args.cmd == "create-project":
            print(client.create_project(args.name))
        elif args.cmd == "delete-project":
            client.delete_project(args.project_id)
            print("deleted", args.project_id)
        elif args.cmd == "nodes":
            for n in client.nodes(args.project_id):
                print(
                    f"{n['node_id']}	{n['name']}	{n['node_type']}	"
                    f"{n['status']}	console={n.get('console')}"
                )
        elif args.cmd in (
            "add-router", "add-switch", "add-vpcs",
            "add-windows7", "add-pc",
        ):
            add_node(
                client, args.project_id, args.kind,
                args.name, args.x, args.y
            )
        elif args.cmd == "link":
            print(client.create_link(
                args.project_id,
                args.node1, args.adapter1,
                args.node2, args.adapter2,
            ))
        elif args.cmd == "start":
            client.start_all(args.project_id)
            print("started", args.project_id)
        elif args.cmd == "stop":
            client.stop_all(args.project_id)
            print("stopped", args.project_id)
        return 0
    except (GNS3Error, KeyError) as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
