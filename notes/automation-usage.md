# AI-LAB Automation Usage

Rocky AI-LAB is the execution host. GNS3 VM is the current GNS3 server/compute.

## Baseline checks

/opt/ai-lab/scripts/gns3_healthcheck.py

This checks API, compute, required templates and required image hashes.

## GNS3 lifecycle

/opt/ai-lab/scripts/labctl.py projects
/opt/ai-lab/scripts/labctl.py create-project <name>
/opt/ai-lab/scripts/labctl.py nodes <project_id>
/opt/ai-lab/scripts/labctl.py start <project_id>
/opt/ai-lab/scripts/labctl.py stop <project_id>
/opt/ai-lab/scripts/labctl.py delete-project <project_id>

## Create lab nodes

/opt/ai-lab/scripts/labctl.py add-router <project_id> R1 100 100
/opt/ai-lab/scripts/labctl.py add-switch <project_id> SW1 400 100
/opt/ai-lab/scripts/labctl.py add-vpcs <project_id> VPCS1 700 100
/opt/ai-lab/scripts/labctl.py add-windows7 <project_id> WIN7 700 250
/opt/ai-lab/scripts/labctl.py add-pc <project_id> PC1 700 400
## Link nodes

Use node IDs returned by the nodes command.

Example:

/opt/ai-lab/scripts/labctl.py link <project_id> <node1_id> 0 <node2_id> 0

Adapter numbering starts at 0.

## Lifecycle self-test

/opt/ai-lab/scripts/ccna_selftest.py

Creates a disposable IOSv -> IOSvL2 -> VPCS topology, verifies lifecycle state, then deletes it.

## Device CLI self-test

/opt/ai-lab/scripts/ccna_cli_selftest.py

Creates a disposable IOSv, IOSvL2, VPCS and Linux Core set, verifies CLI prompt/login handling, runs show/shell commands and configuration commands, then deletes the project.

## Direct device console

lib/device_console.py

The console driver is normally used by higher-level automation rather than manually.

It connects to a node's GNS3 Telnet console port and provides:

- prompt detection
- command sending
- command output collection
- Linux Core login handling
- session cleanup
- startup/boot prompt handling

Windows 7 is not automated through this framework. Use the GNS3 GUI for manual GUI interaction.

## Configuration

configs/gns3.env

Contains the current API host, compute ID and template IDs.

Do not put credentials or secrets in this file.

## Windows 7 manual endpoint

Windows 7 is intentionally operated manually through the GNS3 GUI when a lab requires GUI interaction.

The automation layer can create the Windows 7 node, connect its network link and start/stop the project. GUI configuration and application interaction remain manual.