# Guidance for AI assistants

Use this file as the working guide when helping with this repository. The user’s request for the current task determines what actions are authorized.

## Read before planning a lab

1. Read [README.md](README.md) for the project overview.
2. Read [01_GNS3_ENVIRONMENT.md](01_GNS3_ENVIRONMENT.md) for the reference machines, images, templates, versions, and IP assignments.
3. Read [CCNA_AI_LAB_AUTOMATION.md](CCNA_AI_LAB_AUTOMATION.md) and [notes/automation-usage.md](notes/automation-usage.md) for the automation interface and commands.
4. Read [docs/REBUILD.md](docs/REBUILD.md) when setting up or restoring a machine.

Do not assume this repository’s history or a previous chat is available. These files are the project context.

## Architecture and reference addresses

- GNS3 Desktop on Windows is the visual client.
- GNS3 VM is the GNS3 Main server and QEMU compute host. In the reference setup it is started separately in VMware and reached at `192.168.227.128:80`.
- Rocky Linux is an external automation host, not a GNS3 server. Its workspace is `/opt/ai-lab`.
- RDC/MCP is an external, separately authorized route for the AI to access Rocky.

Reference IP map (replace values for another installation):

| Address | Machine/interface | Role |
|---|---|---|
| `192.168.227.1/24` | Windows host-only adapter | GNS3 management network host endpoint |
| `192.168.227.10/24` | Rocky `ens224` | GNS3 management; no default route |
| `192.168.227.128/24` | GNS3 VM | GNS3 API, Telnet console host, Desktop Main server |
| `192.168.255.129/24` | Rocky `ens160` | VMware NAT and default route |

These are reference values, not universal defaults. Before using the scripts, verify the live GNS3 Main server address and query that server for its compute and template IDs. Update the local ignored `configs/gns3.env` for the target machine. Do not print or commit its contents; use `configs/gns3.env.example` as the safe reference.

## Device and image notes

- Reference images were reported by the owner as coming from Cisco Modeling Labs Free 2.10.
- GNS3 `.gns3a` files describe appliance templates and expected image files; they are not the router or switch operating system images.
- IOSvL2 is primarily a Layer 2 switch and also has some Layer 3 features, including SVI forwarding and inter-VLAN routing. See [Cisco documentation](https://developer.cisco.com/docs/modeling-labs/iosvl2/).
- Do not add or redistribute Cisco IOS, Windows, or other licensed guest image binaries. The repository records names, versions, and checksums to identify user-supplied images.
- Windows 7 is a manual GUI endpoint; the CLI automation does not configure its desktop applications.

## Using the automation

- Use `python3 scripts/labctl.py` for GNS3 API lifecycle operations and `lib/device_console.py` for device console interaction. The scripts expect the project to be installed at `/opt/ai-lab`; see the rebuild guide before using a different path.
- Check the lab request and current GNS3 inventory before creating nodes. Template IDs are specific to a GNS3 server; query them instead of assuming the example IDs are valid elsewhere.
- Before configuring a lab, write down the requested topology, device names, interface connections, VLANs, and IP addressing. Keep lab-specific addressing separate from the infrastructure IP map above.
- Do not change a real project, image, template, server setting, or device configuration unless the user asked for that change. Prefer a new project for an authorized lab task and report its project ID.
- Do not delete an existing user project or run cleanup against a project you did not create for the current task. Ask before any deletion when project ownership or disposability is unclear.
- Self-tests create disposable projects, start nodes, and may configure devices. Run them only when the user asks for validation or authorizes the resource use.
- For verification, distinguish infrastructure health from lab correctness. A healthcheck does not prove that a topology meets the CCNA task requirements.
- For a completed learner lab, report the created project, device/port connections, IP/VLAN plan, commands applied, and the actual verification outputs. Explain why the configuration works and give the learner an ordered manual recreation exercise. Clearly label any part the scripts could not verify; do not claim complete validation without evidence.

## Secrets and public repository

- Never read secrets aloud, copy them into chat, or commit them. Keep `configs/gns3.env`, credentials, API tokens, private keys, and RDC authorization outside Git.
- Commit only the tracked example config. Check `git status` and tracked file paths before publishing changes.
- The MIT license applies only to original repository code and documentation. It grants no rights to Cisco/Microsoft images or third-party assets.
