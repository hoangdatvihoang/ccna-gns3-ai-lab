# CCNA AI-LAB Automation

## 1. Purpose

This file documents the reusable automation layer for the CCNA Project.

It explains:

- where automation runs
- how GNS3 is controlled
- which files provide the automation
- how Cisco/Linux/VPCS CLI interaction works
- how Windows 7 is handled
- how to validate the framework

This is an implementation reference. A specific CCNA lab requirement remains the authority for its topology and configuration.

## 2. Current architecture

```text
ChatGPT
   │
   │ planning / orchestration via RDC/MCP access to Rocky
   ▼
Rocky Linux 10.3 — AI-LAB
   │
   │ GNS3 REST API + Telnet CLI
   ▼
GNS3 VM 2.2.63 — Main server
   │
   ├── IOSv 15.9(3)M12
   ├── IOSvL2 15.2(20200924:215240), image dated 2020
   ├── VPCS
   ├── Linux Core 4.7.7
   └── Windows 7 (manual GUI)
```

The Windows GNS3 GUI remains the visual frontend. Automation does not depend on mouse-driven GNS3 canvas editing.

For the reference setup, GNS3 Desktop connects to `192.168.227.128:80` as a remote Main server. GNS3 VM integration and the Desktop local server are disabled; the VM is started separately in VMware. Rocky is an external automation host, not a GNS3 server. RDC/MCP is the separately authorized remote execution path used by the AI to reach Rocky.

## 3. Automation scope

### Automated

- GNS3 project lifecycle
- node creation from templates
- link creation
- start/stop lifecycle
- GNS3 inventory and baseline checks
- Telnet console interaction with IOSv
- Telnet console interaction with IOSvL2
- Telnet console interaction with VPCS
- Telnet console interaction with Linux Core
- CLI output verification

### Manual

Windows 7 GUI/application interaction is manual through the GNS3 GUI.

The framework may create and start/stop the Windows 7 node, but desktop/application interaction remains manual.

## 4. Workspace

```text
/opt/ai-lab/
├── README.md
├── .gitignore
├── requirements.txt
├── lib/
│   ├── __init__.py
│   ├── gns3_api.py
│   └── device_console.py
├── configs/
│   └── gns3.env.example (copy to local gns3.env)
├── scripts/
│   ├── labctl.py
│   ├── gns3_healthcheck.py
│   ├── ccna_selftest.py
│   └── ccna_cli_selftest.py
├── notes/
│   └── automation-usage.md
└── backups/
```

Temporary/debug directories and Python cache are not part of the canonical workspace.

## 5. GNS3 API layer

`lib/gns3_api.py` is the Python REST client.

It provides the reusable primitives for:

- version and server queries
- project create/list/delete
- template queries
- compute queries
- image inventory queries
- node create/list
- link create/list
- start/stop operations

`labctl.py` and the self-tests use this layer.

## 6. CLI control layer

`lib/device_console.py` provides `GNS3ConsoleSession`.

Current transport:

`/usr/bin/telnet` → `pexpect`

The driver handles:

- Telnet connection
- boot/prompt detection
- Linux Core login prompts
- command send/receive
- ANSI/control-sequence cleanup
- session cleanup

The Telnet path is used for IOSv, IOSvL2, VPCS and Linux Core.

## 7. Configuration

Create local `configs/gns3.env` from the tracked `configs/gns3.env.example`. The runtime file contains connection and template identifiers, including:

- GNS3 API host
- console host
- compute ID
- IOSv template ID
- IOSvL2 template ID
- VPCS template ID
- Windows 7 template ID
- Linux Core template ID

Do not place passwords, API tokens, or other secrets in this file.

## 8. `labctl.py`

Common commands:

```text
python3 /opt/ai-lab/scripts/labctl.py version
python3 /opt/ai-lab/scripts/labctl.py templates
python3 /opt/ai-lab/scripts/labctl.py computes
python3 /opt/ai-lab/scripts/labctl.py projects
python3 /opt/ai-lab/scripts/labctl.py create-project <name>
python3 /opt/ai-lab/scripts/labctl.py nodes <project_id>
python3 /opt/ai-lab/scripts/labctl.py add-router <project_id> R1 100 100
python3 /opt/ai-lab/scripts/labctl.py add-switch <project_id> SW1 400 100
python3 /opt/ai-lab/scripts/labctl.py add-vpcs <project_id> PC1 700 100
python3 /opt/ai-lab/scripts/labctl.py add-windows7 <project_id> WIN1 700 250
python3 /opt/ai-lab/scripts/labctl.py add-pc <project_id> LINUX1 700 400
python3 /opt/ai-lab/scripts/labctl.py link <project_id> <node1_id> 0 <node2_id> 0
python3 /opt/ai-lab/scripts/labctl.py start <project_id>
python3 /opt/ai-lab/scripts/labctl.py stop <project_id>
python3 /opt/ai-lab/scripts/labctl.py delete-project <project_id>
```

Adapter numbering starts at `0`.

Project and topology names must come from the lab requirement or the current working task. Do not hard-code a reusable project name into this source file.

## 9. Healthcheck

Run:

`python3 /opt/ai-lab/scripts/gns3_healthcheck.py`

It checks:

- GNS3 API availability/version
- connected compute
- required template IDs
- required image inventory and MD5 values
- project API availability

A healthcheck PASS means the baseline infrastructure is consistent. It does not prove that a lab topology or configuration is correct.

## 10. Lifecycle self-test

Run:

`python3 /opt/ai-lab/scripts/ccna_selftest.py`

The test creates a disposable router → switch → VPCS project, verifies node/link lifecycle, then stops and deletes the project.

This verifies the topology/lifecycle layer, not Cisco configuration correctness.

## 11. Device CLI self-test

Run:

`python3 /opt/ai-lab/scripts/ccna_cli_selftest.py`

The test creates a disposable set containing:

- IOSv
- IOSvL2
- VPCS
- Linux Core

It verifies:

- console connection
- boot/prompt detection
- Linux Core login handling
- show/shell commands
- configuration commands
- returned state/output
- disposable-project cleanup

The current implementation uses Telnet through `pexpect` for all four device types.

## 12. Windows 7 handling

Windows 7 remains available as a GUI endpoint in GNS3.

Automation may:

- create the node
- include its network link
- start the node
- stop the node
- delete it when appropriate

The user operates the Windows 7 desktop and applications manually through the GNS3 GUI.

## 13. Learning workflow boundary

The automation layer is infrastructure support for the CCNA learning workflow:

```text
Requirement
→ plan topology
→ deploy
→ configure
→ verify
→ troubleshoot
→ exam review
→ apply
```

Automation must not replace the lab requirement, hide configuration changes, or treat a self-test as proof of a specific lab result.

## 14. Safety and cleanup

- Use disposable projects for framework tests.
- Verify project ID before destructive operations.
- Stop disposable projects before deletion when possible.
- Do not store secrets in source/config files.
- Keep temporary/debug artifacts out of the canonical workspace.
- Never assume static context reflects a mutable runtime state.

## 15. Current validated state

Validation was rerun against the live Rocky AI-LAB environment after the hybrid model cleanup.

Result:

- Python compile: PASS
- `pip check`: PASS
- `pexpect`: 4.9.0
- GNS3 API: PASS, version 2.2.63
- Main server compute: connected
- required templates: PASS
- required image MD5 checks: PASS
- lifecycle self-test: PASS
- CLI self-test: PASS for IOSv, IOSvL2, VPCS and Linux Core
- GNS3 Desktop Main server: remote HTTP endpoint `192.168.227.128:80`

The reference IOSv and IOSvL2 images were obtained from Cisco Modeling Labs Free 2.10, according to the lab owner; image binaries are not stored in this repository.

This validation is a snapshot. Future infrastructure changes require rerunning the healthcheck and relevant self-tests.
