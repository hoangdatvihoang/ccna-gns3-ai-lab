# CCNA GNS3 Environment

## 1. Purpose

This file is the stable environment baseline for the CCNA Project.

It describes the available infrastructure and device resource pool. It does **not** define the topology, addressing plan, or configuration of a specific lab.

For mutable runtime values, inspect the live GNS3 environment when the lab requires them.

## 2. Platform

- Host OS: Windows 11 25H2
- VMware Workstation: 26H1
- GNS3 GUI: 2.2.63
- GNS3 VM: 2.2.63
- Rocky AI-LAB: Rocky Linux 10.3 Server with GUI

Architecture:

```text
Windows 11 Host
├── GNS3 GUI 2.2.63
└── VMware Workstation 26H1
    ├── GNS3 VM 2.2.63
    └── Rocky AI-LAB
```

GNS3 GUI is the visual client. The GNS3 VM is the current backend/compute for the virtual lab devices.

## 3. Rocky AI-LAB

Workspace:

`/opt/ai-lab/`

Network:

| Interface | IPv4 | Role |
|---|---|---|
| `ens160` | `192.168.255.129/24` | NAT / Internet / default route |
| `ens224` | `192.168.227.10/24` | GNS3 management network; no default route |

The Rocky machine is the execution and automation host. It is not the GNS3 GUI host.

## 4. GNS3 VM

- Management IP: `192.168.227.128`
- API base: `http://192.168.227.128`
- API endpoint family: `/v2/`
- GNS3 version: `2.2.63`
- CPU: 4 vCPU
- RAM: 8192 MB

Management path:

```text
Rocky AI-LAB 192.168.227.10
        │
        │ 192.168.227.0/24
        │
GNS3 VM 192.168.227.128
```

## 5. Cisco and endpoint resource pool

### IOSv 15.9(3)M12

- Template: `AI-Cisco-IOSv-M12`
- Template ID: `a3373f4e-5807-42f7-a494-24a9a248bbb6`
- Image: `vios-adventerprisek9-m.spa.159-3.m12.qcow2`
- Image MD5: `61d2d7cf16c8a3efa01db6545dcecdfd`
- QEMU x86_64
- 4 adapters
- 512 MB RAM
- 1 CPU
- Telnet console

### IOSvL2 15.2(20200924:215240), image dated 2020

- Template: `AI-Cisco-IOSvL2-15.2`
- Template ID: `ade504c5-48ef-4c90-9fce-d14da70b88b6`
- Image: `vios_l2-adventerprisek9-m.ssa.high_iron_20200929.qcow2`
- Image MD5: `99ecab32de12410c533e6abd4e9710aa`
- QEMU x86_64
- 16 adapters
- 768 MB RAM
- 1 CPU
- Telnet console

The Cisco IOSv and IOSvL2 images in this reference setup were obtained from Cisco Modeling Labs Free 2.10, according to the lab owner. The images themselves are not included in this repository.

### VPCS

- Template: `VPCS`
- Template ID: `19021f99-e36f-394d-b4a1-8aaa902ab9cc`
- Lightweight CLI endpoint

### Windows 7

- Template: `WINDOWS-7`
- Template ID: `07ef1481-1ad6-40d1-ba29-24754dfe3894`
- Image: `Win7-lite-hda.qcow2`
- Image MD5: `f96d8aa1ee23a4e56b00ec2b674493bf`
- QEMU guest
- 512 MB RAM
- 1 CPU
- 1 Ethernet adapter
- GNS3 console type: VNC

Windows 7 is a **manual GUI endpoint**. It is not part of the CLI automation path.

### Linux Core 4.7.7

- Template: `PC`
- Template ID: `2d5cca0f-b912-4e57-a7cf-0d628efcd9af`
- Image: `linux-core-4.7.7.img`
- Image MD5: `03caf789546add25a1b060a80217ea39`
- QEMU guest
- 256 MB RAM
- 1 CPU
- 1 Ethernet adapter
- Telnet console
- Default naming: `PC-{0}`

Windows 7 uses the default naming format `WINDOWS-7-{0}`.

## 6. Additional baseline image

- `IOSv_startup_config.img`
- MD5: `bc605651c4688276f81fd59dcf5cc786`

## 7. Topology rule

The devices above are a **resource pool**, not a fixed topology.

A specific lab requirement determines:

- node count
- node roles
- links
- interface selection
- addressing
- VLANs
- routing
- security configuration
- verification requirements

Do not assume that every lab uses every available device.

## 8. GNS3 server model

The current model is:

```text
GNS3 GUI
    ↓
GNS3 VM / Main server
    ↓
QEMU / VPCS devices
```

The GUI is used for visual topology work and manual GUI interaction. The automation host communicates with the GNS3 backend through its REST API and device Telnet consoles.

## 9. Live inspection rule

Before using environment-dependent values, inspect the live state when necessary.

Examples:

- project and node IDs
- node state
- console port
- interface mapping
- current links
- available templates/images
- running topology

A static baseline file must not be treated as proof of a mutable runtime state.
