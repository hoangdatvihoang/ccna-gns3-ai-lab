#!/usr/bin/env python3
from __future__ import annotations

import sys

sys.path.insert(0, "/opt/ai-lab")

from lib.gns3_api import GNS3Client, load_env


def main() -> int:
    client = GNS3Client()
    env = load_env()
    checks: list[tuple[str, bool, str]] = []

    try:
        version = client.version()
        checks.append(("GNS3 API", True, str(version)))
    except Exception as exc:
        checks.append(("GNS3 API", False, str(exc)))

    try:
        computes = client.computes()
        detail = [
            (c["compute_id"], c["name"], c.get("connected"))
            for c in computes
        ]
        checks.append((
            "Compute connected",
            any(c.get("connected") for c in computes),
            str(detail),
        ))
    except Exception as exc:
        checks.append(("Compute connected", False, str(exc)))

    try:
        templates = {t["name"]: t for t in client.templates()}
        required_templates = {
            "AI-Cisco-IOSv-M12": env["GNS3_IOSV_TEMPLATE_ID"],
            "AI-Cisco-IOSvL2-15.2": env["GNS3_IOSVL2_TEMPLATE_ID"],
            "VPCS": env["GNS3_VPCS_TEMPLATE_ID"],
            "WINDOWS-7": env["GNS3_WINDOWS7_TEMPLATE_ID"],
            "PC": env["GNS3_LINUXCORE_TEMPLATE_ID"],
        }
        ok = all(
            name in templates and templates[name]["template_id"] == tid
            for name, tid in required_templates.items()
        )
        detail = [
            (name, templates.get(name, {}).get("template_id"))
            for name in required_templates
        ]
        checks.append(("Templates", ok, str(detail)))
    except Exception as exc:
        checks.append(("Templates", False, str(exc)))

    try:
        images = client.compute_images("local", "qemu")
        by_name = {i["filename"]: i for i in images}
        expected = {
            "vios-adventerprisek9-m.spa.159-3.m12.qcow2":
                "61d2d7cf16c8a3efa01db6545dcecdfd",
            "vios_l2-adventerprisek9-m.ssa.high_iron_20200929.qcow2":
                "99ecab32de12410c533e6abd4e9710aa",
            "IOSv_startup_config.img":
                "bc605651c4688276f81fd59dcf5cc786",
            "Win7-lite-hda.qcow2":
                "f96d8aa1ee23a4e56b00ec2b674493bf",
            "linux-core-4.7.7.img":
                "03caf789546add25a1b060a80217ea39",
        }
        for filename, md5 in expected.items():
            actual = by_name.get(filename, {}).get("md5sum")
            checks.append((
                f"Image {filename}",
                actual == md5,
                str(actual),
            ))
    except Exception as exc:
        checks.append(("QEMU image inventory", False, str(exc)))

    try:
        projects = client.projects()
        checks.append((
            "Project API",
            True,
            f"{len(projects)} project(s) visible",
        ))
    except Exception as exc:
        checks.append(("Project API", False, str(exc)))

    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    return 0 if all(ok for _, ok, _ in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
