# CCNA GNS3 AI Lab

A reproducible CCNA learning lab where ChatGPT can build a requested GNS3 lab, verify it through device CLI/API checks, then explain the topology and commands so the learner can reproduce it manually. GNS3 VM runs the lab, GNS3 Desktop is the visual client, and Rocky Linux hosts the automation scripts that the AI reaches through Remote Desktop Commander (RDC/MCP).

**Người Việt:** xem [README.vi.md](README.vi.md) và [hướng dẫn dựng lại bằng tiếng Việt](docs/REBUILD.vi.md).

## Architecture

```text
You / AI
  └─ Remote Desktop Commander (RDC/MCP) → Rocky AI-LAB
       └─ Python scripts → GNS3 REST API + Telnet → GNS3 VM (Main server)
GNS3 Desktop ────────────────────────────────────────┘ visual client
```

- **GNS3 VM** runs QEMU appliances and VPCS. It is the GNS3 Main server.
- **GNS3 Desktop** connects to the GNS3 VM as a remote server for the current setup. The VM is started separately in VMware Workstation; the GNS3 VM integration and local server options in Desktop are disabled.
- **Rocky AI-LAB** is a separate automation host. It is not a GNS3 server. Scripts on Rocky call the GNS3 API and Telnet consoles.
- **RDC/MCP** is the external access path used by the AI to run commands on Rocky. Each person must install/authorize their own RDC device and ChatGPT connection; RDC credentials or connection tokens are not part of this repository.

## How the AI-assisted lab workflow is intended to work

1. The learner gives ChatGPT a CCNA objective or lab requirement and asks it to read `AGENTS.md` plus the environment and automation references.
2. The AI turns the requirement into a proposed topology, device/interface map, VLAN/IP plan, and verification checklist. It explains assumptions before making changes that the request did not authorize.
3. With RDC/MCP authorized and Rocky online, the AI runs the repository scripts on Rocky. Those scripts call the GNS3 REST API to create the project, add nodes, connect links and control node/project lifecycle on the GNS3 VM Main server. Device CLI checks use Telnet through `pexpect`.
4. The AI checks the resulting state and command output, reports what passed or failed, and distinguishes observed evidence from assumptions. A self-test or healthy server alone does not prove that a requested CCNA design is correct.
5. After the lab is verified, the AI teaches it back: topology and port map, addressing table, commands, expected outputs, reasoning, and a manual recreation sequence for the learner.

This repository provides the automation building blocks, not a universal solver for every possible lab. The AI can automate the GNS3 lifecycle and device CLI paths represented by these scripts; new device types, unsupported commands, GUI-only tasks, or a lab-specific verification method may need additional work or manual checks. Windows 7 desktop/application interaction remains manual.

For a new AI chat, start with [`AGENTS.md`](AGENTS.md). For a new learner, start with [`README.vi.md`](README.vi.md), then follow the rebuild guide before asking the AI to create a lab.

## Current reference environment

See [01_GNS3_ENVIRONMENT.md](01_GNS3_ENVIRONMENT.md) for hardware, templates, image names and checksums. The addresses below describe the original lab and are examples to replace on another network.

| Machine / interface | Example IPv4 | Role |
|---|---:|---|
| Windows host / VMware host-only adapter | `192.168.227.1/24` | GNS3 Desktop host-side management interface |
| Rocky `ens160` | `192.168.255.129/24` | NAT / Internet and default route |
| Rocky `ens224` | `192.168.227.10/24` | GNS3 management network; no default route |
| GNS3 VM management interface | `192.168.227.128/24` | GNS3 API and device console server |

GNS3 API and console host in the example config point to the **GNS3 VM** at `192.168.227.128`; Rocky reaches it on `ens224`. Do not point these settings at the Rocky address or at the Windows host. On another setup, use the actual addresses reachable from Rocky and Desktop, and keep the GNS3 management subnet consistent.

## Devices and images in the reference lab

- Cisco IOSv router 15.9(3)M12
- Cisco IOSvL2 Layer 2 switch image (2020), with some Layer 3 functions
- VPCS endpoint
- Linux Core 4.7.7 endpoint
- Windows 7 GUI endpoint (manual interaction)

The lab owner reports that the Cisco IOSv and IOSvL2 images in this setup were obtained from **Cisco Modeling Labs Free 2.10**. This repository contains no Cisco or Windows guest image binaries. Obtain images through a source and license that permits your intended use. The filenames, versions and checksums are documented for identification only.

Cisco describes IOSvL2 as primarily a Layer 2 switch; the image also includes Layer 3 features such as SVI forwarding and inter-VLAN routing. Feature availability can depend on the image and configuration. See [Cisco's IOSvL2 documentation](https://developer.cisco.com/docs/modeling-labs/iosvl2/).

GNS3 `.gns3a` appliance files are templates: they describe a node and expected image filenames/checksums; they do not contain the router/switch operating system image. Import the Cisco IOSv or IOSvL2 appliance into GNS3 Desktop, select the matching image, and install the template/image on the GNS3 VM Main server. IOSv requires the separate `IOSv_startup_config.img` support disk as declared by the GNS3 appliance.

## Rebuild from scratch

Follow [docs/REBUILD.md](docs/REBUILD.md) for a complete rebuild, including host setup, VMware networking, GNS3 Desktop remote-server configuration, `.gns3a` import, Rocky dependencies, IP mapping, local config creation, validation and RDC setup. Start at the top and follow the numbered sections in order.

The repository includes the automation source and the Markdown operating notes from `/opt/ai-lab`. After cloning, use the checklist in `docs/REBUILD.md` to install dependencies, create your own ignored `configs/gns3.env`, replace addresses and template IDs with those from your GNS3 server, and register RDC separately. For an AI assistant with no prior chat context, start with [AGENTS.md](AGENTS.md), then use these references:

- [01_GNS3_ENVIRONMENT.md](01_GNS3_ENVIRONMENT.md): reference inventory of the original machine, images, templates and IP assignments.
- [CCNA_AI_LAB_AUTOMATION.md](CCNA_AI_LAB_AUTOMATION.md): what the automation scripts do and how the architecture is wired.
- [notes/automation-usage.md](notes/automation-usage.md): quick command reference.
- [docs/REBUILD.md](docs/REBUILD.md): step-by-step instructions for rebuilding on a new or reinstalled machine.

The reference IPs and template IDs describe the existing lab; they are not universal defaults. The rebuild guide identifies which system each IP belongs to and how to replace them. The repository intentionally excludes live `configs/gns3.env`, credentials, and licensed VM images. Keep a private backup of machine-specific config or recreate it from `configs/gns3.env.example`.

## Rocky automation workspace

The project files are designed to be installed at `/opt/ai-lab/` on Rocky:

```text
lib/                 GNS3 REST API and Telnet console clients
scripts/labctl.py    project/node/link lifecycle CLI
scripts/gns3_healthcheck.py
scripts/ccna_selftest.py
scripts/ccna_cli_selftest.py
configs/gns3.env.example
```

`configs/gns3.env` is a local runtime config and must not be committed. Start from `configs/gns3.env.example` and edit it for your network. The example `.gitignore` excludes the runtime config.

## Quick validation

```bash
cd /opt/ai-lab
python3 -m compileall -q lib scripts
python3 -m pip check
python3 scripts/labctl.py version
python3 scripts/gns3_healthcheck.py
```

The self-tests create disposable GNS3 projects and configure disposable nodes before cleanup; run them only when the GNS3 server is available and the lab can tolerate temporary resource use:

```bash
python3 scripts/ccna_selftest.py
python3 scripts/ccna_cli_selftest.py
```

Windows 7 is a manual GUI endpoint and is not covered by the CLI self-test. A self-test validates the automation path, not the correctness of a particular CCNA lab.

## Safety and sharing

- Never commit IOS, Windows, or other proprietary VM images, passwords, API tokens, RDC credentials, or live lab project files.
- Keep only image metadata/checksums and setup instructions here.
- Use disposable projects for self-tests. Confirm the project ID before using `delete-project`.
- Replace the reference IPs, template IDs, image filenames and checksums with values from the target GNS3 environment.
- See [CCNA_AI_LAB_AUTOMATION.md](CCNA_AI_LAB_AUTOMATION.md) for command and implementation details.

## License and third-party content

The [MIT License](LICENSE) applies only to the original code and documentation authored for this repository. It does not grant rights to Cisco or Microsoft software/images, third-party appliance files, product names, or trademarks. Follow each third party's terms for those materials.
