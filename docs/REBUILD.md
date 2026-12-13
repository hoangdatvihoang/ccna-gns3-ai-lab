# Rebuild the lab from scratch

This guide separates the GNS3 compute server, visual client, and AI automation host. The reference IP plan is private to the original setup; replace it with addresses appropriate for your host-only and NAT networks.

## 1. Reference topology and IP assignments

```text
Windows 11 host
  Host-only adapter: 192.168.227.1/24
       ├── GNS3 Desktop (visual client)
       ├── VMware Workstation
       │    └── GNS3 VM (GNS3 Main server): 192.168.227.128/24
       └── Rocky AI-LAB
            ens224: 192.168.227.10/24 (management, no default route)
            ens160: 192.168.255.129/24 (NAT, Internet, default route)
```

| Address | Assign to | Purpose | Must be reachable from |
|---|---|---|---|
| `192.168.227.1/24` | Windows host-only adapter | Management network host endpoint | Rocky and GNS3 VM |
| `192.168.227.10/24` | Rocky `ens224` | Rocky-to-GNS3 management path | GNS3 VM |
| `192.168.227.128/24` | GNS3 VM management NIC | GNS3 API, Telnet consoles, Desktop Main server | Rocky and Windows Desktop |
| `192.168.255.129/24` | Rocky `ens160` | NAT/Internet; default route | Internet through VMware NAT |

The management subnet is `192.168.227.0/24`. Only `ens160` has the default route. Do not set the default gateway on `ens224`. These values are examples: if your host-only subnet, VMware NAT subnet, or DHCP assignments differ, update every dependent setting consistently. Do not reuse these exact addresses when they conflict with your network.

## 2. Install and connect the GNS3 VM

1. Install GNS3 Desktop and VMware Workstation on the Windows host.
2. Import/install the GNS3 VM that matches the GNS3 version you intend to use. Start the VM in VMware before opening GNS3 Desktop for this remote-server architecture.
3. Give the GNS3 VM a management address reachable from both Windows Desktop and Rocky. In this reference setup it is `192.168.227.128/24` on the host-only GNS3 management network.
4. In GNS3 Desktop, open **Edit → Preferences → Server → Main server**. Leave **Enable local server** unchecked. Set protocol **HTTP**, host to the GNS3 VM address, port **80**, and authentication off unless you explicitly configured authentication. The reference is `192.168.227.128:80`.
5. In **Edit → Preferences → GNS3 VM**, leave **Enable the GNS3 VM** unchecked for this manually started VM/remote Main server arrangement. Do not switch to the integrated VM lifecycle mode unless you intend to change the architecture.
6. The Setup Wizard path that matches this arrangement is **Run appliances on a remote server (advanced usage)**. Enter the GNS3 VM management IP and port 80. Do not enter the Rocky IP.
7. Verify the GNS3 Desktop Main server shows connected and that a template list can be loaded.

GNS3 Desktop is the client/UI. The GNS3 VM is the Main server and QEMU compute. Rocky is neither of these.

## 3. Add IOS appliances and images to the GNS3 VM

1. Obtain Cisco Modeling Labs Free from [Cisco Software Central](https://software.cisco.com/download/home/286193282/type/286326381/release/CML-Free). The owner of the reference lab reports using CML-Free 2.10. Follow Cisco's license and use terms for the images. The repository does not redistribute IOSv/IOSvL2 or Windows guest images.
2. In GNS3 Desktop, import the GNS3 appliance template (`.gns3a`) for **Cisco IOSv** and/or **Cisco IOSvL2** from GNS3's appliance registry/Marketplace.
3. Treat the `.gns3a` file as a template/manifest. It lists versions, expected filenames, hashes and recommended node settings; it is not the router or switch OS image.
4. In the required-files page, select the entry matching the image you possess. Confirm the filename/checksum and that the wizard finds the file. Select the GNS3 VM/Main server as the server/compute destination and finish the import.
5. For the reference IOSv template, the appliance also requires `IOSv_startup_config.img`, a small support disk. It is separate from the IOSv `.qcow2` operating-system image. The GNS3 appliance manifest provides its expected checksum and source.
6. For IOSvL2, select the version matching the `vios_l2-adventerprisek9-m.ssa.high_iron_20200929.qcow2` image in the reference environment.
7. Confirm the templates appear in GNS3 Desktop and that the GNS3 API sees them on the Main server.

The reference filenames, versions, template IDs, and checksums are recorded in [../01_GNS3_ENVIRONMENT.md](../01_GNS3_ENVIRONMENT.md). Replace that inventory with values returned by the target server. Do not commit image files to GitHub.

### Reference screenshots

The screenshots below document the observed GNS3 appliance selections and reference image filenames. They are screenshots only; the image binaries are not included.

![GNS3 IOSv appliance import showing IOSv 15.9(3)M12 ready to install](../assets/screenshots/gns3-iosv-import.png)

![GNS3 IOSvL2 appliance import showing the installed 2020 image](../assets/screenshots/gns3-iosvl2-import.png)

![GNS3 IOSv and IOSvL2 image filenames in the reference folder](../assets/screenshots/cisco-image-filenames.png)

![GNS3 IOSvL2 template details and image filename](../assets/screenshots/iosvl2-template-details.png)

![GNS3 IOSv template details and image filename](../assets/screenshots/iosv-template-details.png)

## 4. Prepare Rocky Linux as an external automation host

Install Rocky Linux with two VMware virtual NICs:

- NAT NIC `ens160`: Internet access and default route. Reference `192.168.255.129/24`.
- Host-only/management NIC `ens224`: GNS3 VM reachability, no default route. Reference `192.168.227.10/24`.

On Rocky, install the runtime tools using the distribution package manager. Package naming can vary slightly by Rocky release:

```bash
sudo dnf install -y git python3 python3-pip telnet
```

The project requires Python 3 and `pexpect` (pinned in `requirements.txt`). Git is needed for clone/pull/push; GitHub CLI is optional, not required. Configure a Git author identity for your own checkout if you commit from Rocky:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Clone this repository and install it at the path expected by the scripts:

```bash
sudo git clone https://github.com/hoangdatvihoang/ccna-gns3-ai-lab.git /opt/ai-lab
sudo chown -R "$(id -un):$(id -gn)" /opt/ai-lab
cd /opt/ai-lab
python3 -m pip install --user -r requirements.txt
```

If your system enforces PEP 668, use a virtual environment and ensure scripts run with that environment's Python:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 5. Create the local GNS3 connection config

The repo contains `configs/gns3.env.example`; the live `configs/gns3.env` is ignored by Git. Copy and edit it:

```bash
cp configs/gns3.env.example configs/gns3.env
nano configs/gns3.env
```

Map each value to the device it represents:

| Config key | Value belongs to | Reference value |
|---|---|---|
| `GNS3_API_URL` | GNS3 VM Main server HTTP API | `http://192.168.227.128` |
| `GNS3_CONSOLE_HOST` | GNS3 VM Telnet console listener | `192.168.227.128` |
| `GNS3_COMPUTE_ID` | GNS3 compute ID from API | `local` |
| `GNS3_IOSV_TEMPLATE_ID` | IOSv router template in GNS3 | UUID in example config |
| `GNS3_IOSVL2_TEMPLATE_ID` | IOSvL2 switch template in GNS3 | UUID in example config |
| `GNS3_VPCS_TEMPLATE_ID` | VPCS endpoint template | UUID in example config |
| `GNS3_WINDOWS7_TEMPLATE_ID` | Windows GUI endpoint template | UUID in example config |
| `GNS3_LINUXCORE_TEMPLATE_ID` | Linux Core endpoint template | UUID in example config |

Template IDs are generated by a GNS3 installation and may differ. Get them from **GNS3 Desktop → Preferences/templates**, or run `python3 scripts/labctl.py templates` after API connectivity is configured. Replace IDs in `gns3.env` with IDs from the destination Main server. This reference API has no authentication; if you enable authentication, configure credentials using a private mechanism and never commit them.

## 6. Verify network, API, images and scripts

First confirm Rocky has the two interfaces and the expected routing:

```bash
ip -br -4 addr
ip route
ping -c 3 192.168.227.128
curl --fail http://192.168.227.128/v2/version
```

Then from `/opt/ai-lab`:

```bash
python3 -m compileall -q lib scripts
python3 -m pip check
python3 scripts/labctl.py version
python3 scripts/labctl.py computes
python3 scripts/labctl.py templates
python3 scripts/gns3_healthcheck.py
```

The healthcheck expects the reference template names/IDs and image hashes in `scripts/gns3_healthcheck.py`; update that baseline if your templates or image files differ. It checks infrastructure consistency, not the correctness of a particular lab topology.

The self-tests create temporary GNS3 projects and start nodes. Run only when you can spare the VM resources and confirm the cleanup policy is acceptable:

```bash
python3 scripts/ccna_selftest.py
python3 scripts/ccna_cli_selftest.py
```

The CLI self-test changes configuration on disposable nodes and deletes its disposable project on completion. Windows 7 is a manual VNC/GUI endpoint and is not included in CLI testing.

## 7. Connect an AI through RDC/MCP

RDC (Desktop Commander Remote) has two parts that must be connected: an agent running on the target Rocky Linux machine and the Remote Desktop Commander connector in ChatGPT. Connecting the ChatGPT app alone does not give it access to Rocky.

1. In ChatGPT, open [Remote Desktop Commander](https://mcp.desktopcommander.app/) and choose Connect. Sign in or create an RDC account if prompted.
2. On Rocky, review the [official Linux computer setup guide](https://desktopcommander.app/help/devices/connect-computer), then run the agent setup command:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/wonderwhy-er/DesktopCommanderMCP/main/scripts/remote/remote-linux.sh | sh
   ```

   If Node.js is missing, setup asks before installing it. You can [inspect the setup script on GitHub](https://github.com/wonderwhy-er/DesktopCommanderMCP/blob/main/scripts/remote/remote-linux.sh) first.
3. Complete sign-in with the RDC account. A verification page opens in a browser: compare its code with the terminal code, then select **Verify device**. Do not verify if the codes differ.
4. Keep the terminal/agent running while the AI needs Rocky, and verify the device appears online in RDC/ChatGPT. After Rocky restarts, run the setup command again as instructed by the official guide.

RDC is an external service, so its menus and setup flow may change; follow the official guide if labels differ. Do not store RDC tokens, ChatGPT credentials, passwords, or private keys in the repo or in `gns3.env`. Once connected, the AI can run approved commands on Rocky, such as healthchecks or `labctl.py`, using the files cloned under `/opt/ai-lab`.

The control path is **ChatGPT connector → RDC/MCP → Rocky agent → Rocky scripts → GNS3 REST API/Telnet → GNS3 VM**. RDC does not replace GNS3 Desktop, the GNS3 VM, the REST API, or Telnet.

## 8. Reproduce the reference setup

For the original lab, the recorded recipe is: Cisco Modeling Labs Free 2.10 images (per owner recollection) → GNS3 `.gns3a` appliance templates to inspect/select matching image versions → install templates/images on the GNS3 VM Main server → GNS3 Desktop connects remotely to `192.168.227.128:80` → Rocky at `192.168.227.10` controls GNS3 through Python REST/Telnet scripts → RDC/MCP lets the AI operate those scripts. Preserve the distinction between current reference values and the values a new lab owner must substitute.
