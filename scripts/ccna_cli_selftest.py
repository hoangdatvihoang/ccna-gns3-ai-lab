#!/usr/bin/env python3
from __future__ import annotations

import sys

sys.path.insert(0, "/opt/ai-lab")

from lib.device_console import ConsoleError, GNS3ConsoleSession
from lib.gns3_api import GNS3Client, GNS3Error, load_env


def main() -> int:
    client = GNS3Client()
    env = load_env()
    project = None
    sessions: list[GNS3ConsoleSession] = []

    try:
        project = client.create_project("AI-LAB-CLI-SelfTest", auto_close=False)
        pid = project["project_id"]
        compute_id = env["GNS3_COMPUTE_ID"]

        nodes = {}
        nodes["IOSv"] = client.create_node_from_template(
            pid, env["GNS3_IOSV_TEMPLATE_ID"], "R1", 100, 100,
            compute_id=compute_id,
        )
        nodes["IOSvL2"] = client.create_node_from_template(
            pid, env["GNS3_IOSVL2_TEMPLATE_ID"], "SW1", 400, 100,
            compute_id=compute_id,
        )
        nodes["VPCS"] = client.create_node_from_template(
            pid, env["GNS3_VPCS_TEMPLATE_ID"], "PC1", 700, 100,
            compute_id=compute_id,
        )
        nodes["LinuxCore"] = client.create_node_from_template(
            pid, env["GNS3_LINUXCORE_TEMPLATE_ID"], "CORE1", 1000, 100,
            compute_id=compute_id,
        )

        client.start_all(pid)
        print(
            "Started disposable IOSv, IOSvL2, VPCS and Linux Core nodes.",
            flush=True,
        )

        # IOSv: prompt + show command + configuration command.
        iosv = GNS3ConsoleSession(
            env["GNS3_CONSOLE_HOST"], nodes["IOSv"]["console"], boot_timeout=180
        )
        iosv.connect(pid, nodes["IOSv"]["node_id"])
        sessions.append(iosv)
        iosv.send("enable")
        iosv.send("terminal length 0")
        version = iosv.send("show version")
        if "15.9(3)M12" not in version:
            raise AssertionError("IOSv version verification failed")
        iosv.send("configure terminal")
        iosv.send("interface GigabitEthernet0/0")
        iosv.send("ip address 10.10.10.1 255.255.255.0")
        iosv.send("no shutdown")
        iosv.send("end")
        brief = iosv.send("show ip interface brief")
        if "10.10.10.1" not in brief:
            raise AssertionError("IOSv interface configuration verification failed")
        print("IOSv: PASS", flush=True)

        # IOSvL2: prompt + show command + configuration command.
        l2 = GNS3ConsoleSession(
            env["GNS3_CONSOLE_HOST"], nodes["IOSvL2"]["console"], boot_timeout=180
        )
        l2.connect(pid, nodes["IOSvL2"]["node_id"])
        sessions.append(l2)
        l2.send("enable")
        l2.send("terminal length 0")
        l2_version = l2.send("show version")
        if "IOSv" not in l2_version and "IOSvL2" not in l2_version:
            raise AssertionError("IOSvL2 version verification failed")
        l2.send("configure terminal")
        l2.send("interface GigabitEthernet0/0")
        l2.send("description AI-LAB-CLI-SELFTEST")
        l2.send("end")
        running = l2.send("show running-config interface GigabitEthernet0/0")
        if "AI-LAB-CLI-SELFTEST" not in running:
            raise AssertionError("IOSvL2 interface configuration verification failed")
        print("IOSvL2: PASS", flush=True)

        # VPCS: prompt + show command + configuration command.
        vpcs = GNS3ConsoleSession(
            env["GNS3_CONSOLE_HOST"], nodes["VPCS"]["console"], boot_timeout=60
        )
        vpcs.connect(pid, nodes["VPCS"]["node_id"])
        sessions.append(vpcs)
        vpcs_version = vpcs.send("show version")
        if "Virtual PC Simulator" not in vpcs_version:
            raise AssertionError("VPCS version verification failed")
        vpcs.send("ip 10.10.20.10 255.255.255.0 10.10.20.1")
        vpcs_ip = vpcs.send("show ip")
        if "10.10.20.10" not in vpcs_ip:
            raise AssertionError("VPCS IP configuration verification failed")
        print("VPCS: PASS", flush=True)

        # Linux Core: login + shell command execution.
        core = GNS3ConsoleSession(
            env["GNS3_CONSOLE_HOST"], nodes["LinuxCore"]["console"],
            boot_timeout=60, login_username="tc",
        )
        core.connect(pid, nodes["LinuxCore"]["node_id"])
        sessions.append(core)
        uname = core.send("uname -a")
        if "tinycore" not in uname.lower():
            raise AssertionError("Linux Core uname verification failed")
        identity = core.send("id")
        if "uid=1001(tc)" not in identity:
            raise AssertionError("Linux Core user verification failed")
        print("Linux Core: PASS", flush=True)

        print("GNS3 device CLI self-test: PASS")
        print("  transport: system telnet client via pexpect")
        print("  devices: IOSv, IOSvL2, VPCS, Linux Core")
        print(
            "  verified: prompt/login detection, show/shell commands, "
            "configuration commands",
        )
        return 0

    except (ConsoleError, AssertionError, GNS3Error, KeyError) as exc:
        print(f"GNS3 device CLI self-test: FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        for session in sessions:
            session.close()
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


if __name__ == "__main__":
    raise SystemExit(main())
