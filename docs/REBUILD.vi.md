# Dựng lại CCNA GNS3 AI Lab

Hướng dẫn này dùng để dựng lại môi trường tham chiếu trên máy mới. Các IP trong bảng là giá trị của lab hiện tại; nếu mạng VMware của bạn khác, hãy thay đồng bộ theo IP thật.

## 1. Mô hình và ánh xạ IP

```text
Windows host-only: 192.168.227.1/24
├── GNS3 Desktop (client trực quan)
├── VMware Workstation
│   └── GNS3 VM (Main server): 192.168.227.128/24
└── Rocky Linux (máy automation)
    ├── ens224: 192.168.227.10/24 (quản trị, không default route)
    └── ens160: 192.168.255.129/24 (NAT, có default route)
```

| IP | Gán cho | Dùng làm gì |
|---|---|---|
| `192.168.227.1/24` | Windows host-only adapter | Đầu host của mạng quản trị |
| `192.168.227.10/24` | Rocky `ens224` | Rocky kết nối GNS3 VM |
| `192.168.227.128/24` | GNS3 VM | REST API, Telnet console, Desktop Main server |
| `192.168.255.129/24` | Rocky `ens160` | NAT/Internet và default route |

Mạng quản trị tham chiếu là `192.168.227.0/24`. Chỉ `ens160` dùng default route; không đặt gateway mặc định cho `ens224`. Khi đổi mạng VMware, hãy thay IP ở Rocky, GNS3 VM, Desktop và `configs/gns3.env` cho khớp.

## 2. Cài VMware, GNS3 VM và GNS3 Desktop

1. Cài VMware Workstation và GNS3 Desktop trên Windows.
2. Cài/import GNS3 VM tương ứng với phiên bản GNS3 cần dùng.
3. Khởi động GNS3 VM trong VMware trước khi mở GNS3 Desktop. Mô hình này chạy VM riêng, Desktop kết nối vào VM từ xa.
4. Đặt địa chỉ quản trị cho GNS3 VM sao cho Windows và Rocky đều truy cập được. Giá trị tham chiếu: `192.168.227.128/24`.
5. Trong GNS3 Desktop, mở **Edit → Preferences → Server → Main server**. Bỏ chọn **Enable local server**, chọn HTTP, Host `192.168.227.128`, Port `80`. Chỉ bật authentication nếu server đã được cấu hình xác thực.
6. Trong **Edit → Preferences → GNS3 VM**, để **Enable the GNS3 VM** không chọn cho cách khởi động VM thủ công/remote Main server này.
7. Nếu dùng Setup Wizard, chọn **Run appliances on a remote server (advanced usage)**, nhập IP GNS3 VM và port `80`. Không nhập IP Rocky.
8. Mở Desktop và xác nhận Main server kết nối được, danh sách template tải được.

GNS3 Desktop là client; GNS3 VM là Main server/compute; Rocky là máy automation bên ngoài.

## 3. Cài appliance và image

1. Lấy Cisco Modeling Labs Free từ [Cisco Software Central](https://software.cisco.com/download/home/286193282/type/286326381/release/CML-Free). Chủ lab báo image tham chiếu lấy từ CML-Free 2.10. Tuân theo điều khoản Cisco.
2. Từ GNS3 appliance registry/Marketplace, import template `.gns3a` Cisco IOSv và/hoặc IOSvL2.
3. `.gns3a` là manifest liệt kê filename, checksum và cấu hình node; nó không chứa image router/switch.
4. Ở trang Required files, chọn version khớp với image hiện có. Kiểm tra filename/checksum và đích cài là GNS3 VM/Main server.
5. IOSv trong baseline còn cần `IOSv_startup_config.img` làm support disk riêng, ngoài file IOSv `.qcow2`.
6. IOSvL2 tham chiếu dùng `vios_l2-adventerprisek9-m.ssa.high_iron_20200929.qcow2`.
7. Xác nhận template xuất hiện trong Desktop và trên GNS3 API của Main server.

Repo không phân phối image Cisco, Windows hay image có license. Chỉ đưa filename/version/checksum và hướng dẫn tự cung cấp. Ảnh chụp giao diện tham chiếu nằm trong [`assets/screenshots`](../assets/screenshots/).

### Ảnh tham khảo

Các ảnh dưới đây minh họa những lựa chọn appliance và tên image đã thấy trong môi trường tham chiếu. Repo chỉ lưu ảnh chụp, không chứa image hệ điều hành.

![Wizard import IOSv với IOSv 15.9(3)M12 sẵn sàng cài](../assets/screenshots/gns3-iosv-import.png)

![Wizard import IOSvL2 với image 2020 đã cài](../assets/screenshots/gns3-iosvl2-import.png)

![Tên file image IOSv và IOSvL2 trong thư mục tham chiếu](../assets/screenshots/cisco-image-filenames.png)

![Chi tiết template IOSvL2 và tên image](../assets/screenshots/iosvl2-template-details.png)

![Chi tiết template IOSv và tên image](../assets/screenshots/iosv-template-details.png)

## 4. Cài Rocky Linux làm máy automation

Cài Rocky Linux với hai adapter VMware:

- `ens160`: NAT/Internet, default route. IP tham chiếu `192.168.255.129/24`.
- `ens224`: host-only/quản trị GNS3. IP tham chiếu `192.168.227.10/24`, không default route.

Tên interface có thể khác trên máy mới. Dùng `ip -br -4 addr` để xác định đúng interface trước khi cấu hình.

Cài công cụ cần dùng:

```bash
sudo dnf install -y git python3 python3-pip telnet
```

Clone repo vào đường dẫn scripts đang mong đợi:

```bash
sudo git clone https://github.com/hoangdatvihoang/ccna-gns3-ai-lab.git /opt/ai-lab
sudo chown -R "$(id -un):$(id -gn)" /opt/ai-lab
cd /opt/ai-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 5. Tạo cấu hình GNS3 cục bộ

```bash
cd /opt/ai-lab
cp configs/gns3.env.example configs/gns3.env
nano configs/gns3.env
```

Thay IP API và Telnet console thành IP của **GNS3 VM Main server**, không phải IP Rocky. Thay compute ID/template ID bằng dữ liệu trên GNS3 server đích. Template ID là riêng cho từng server.

`configs/gns3.env` thật bị Git ignore. Không đưa password, token, private key hay thông tin RDC vào file đó hoặc repo. Giữ riêng bản sao cấu hình cần thiết để phục hồi máy.

## 6. Kiểm tra kết nối hạ tầng

Từ Rocky, kiểm tra interface, route và đường tới GNS3 VM:

```bash
ip -br -4 addr
ip route
ping -c 3 192.168.227.128
curl --fail http://192.168.227.128/v2/version
```

Tiếp theo xem server, compute, template và baseline:

```bash
cd /opt/ai-lab
source .venv/bin/activate
python scripts/labctl.py version
python scripts/labctl.py computes
python scripts/labctl.py templates
python scripts/gns3_healthcheck.py
```

Healthcheck chỉ xác nhận baseline hạ tầng/template/image theo cấu hình script. Nó không chứng minh một bài lab riêng đã đúng.

## 7. Kết nối AI qua RDC/MCP

RDC (Desktop Commander Remote) gồm hai phần cần kết nối riêng: agent chạy trên máy đích Rocky Linux và connector Remote Desktop Commander trong ChatGPT. Chỉ cài connector trong ChatGPT là chưa đủ để AI truy cập Rocky.

1. Trong ChatGPT, mở [Remote Desktop Commander](https://mcp.desktopcommander.app/) và chọn kết nối. Đăng nhập/tạo tài khoản RDC nếu được hỏi.
2. Trên Rocky, xem [hướng dẫn kết nối Linux chính thức](https://desktopcommander.app/help/devices/connect-computer), rồi chạy lệnh cài agent:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/wonderwhy-er/DesktopCommanderMCP/main/scripts/remote/remote-linux.sh | sh
   ```

   Nếu thiếu Node.js, trình cài đặt sẽ hỏi trước khi cài. Có thể [xem script trên GitHub](https://github.com/wonderwhy-er/DesktopCommanderMCP/blob/main/scripts/remote/remote-linux.sh) trước khi chạy.
3. Hoàn tất đăng nhập bằng tài khoản RDC. Trang xác minh sẽ mở trong browser: đối chiếu mã trên trang với mã trong terminal rồi mới chọn **Verify device**. Nếu mã không khớp thì không xác minh.
4. Giữ terminal/agent chạy khi AI cần dùng Rocky; xác nhận thiết bị hiển thị online trong RDC/ChatGPT. Sau khi Rocky khởi động lại, chạy lại lệnh setup theo hướng dẫn chính thức.

RDC là dịch vụ bên ngoài repo; trạng thái giao diện và cách kết nối có thể thay đổi, nên dùng trang hướng dẫn chính thức ở trên khi các nhãn menu khác đi. Không đưa token RDC, mật khẩu hoặc thông tin ChatGPT vào repo.

Luồng điều khiển: **ChatGPT connector → RDC/MCP → agent trên Rocky → scripts → GNS3 REST API/Telnet → GNS3 VM**. RDC không thay thế GNS3 Desktop, REST API hay GNS3 VM.

## 8. Dùng AI để dựng rồi học lại lab

1. Gửi cho AI đề bài CCNA và yêu cầu AI đọc `AGENTS.md`, `README.vi.md`, `01_GNS3_ENVIRONMENT.md` và `CCNA_AI_LAB_AUTOMATION.md`.
2. Yêu cầu AI lập topology, tên thiết bị, port, VLAN, IP plan và tiêu chí kiểm chứng trước.
3. Khi muốn AI thực hiện, cấp quyền RDC/MCP và yêu cầu tạo project mới trên GNS3.
4. Yêu cầu AI cấu hình bằng scripts/CLI phù hợp, thu output thật từ GNS3 và kiểm tra theo yêu cầu đề bài.
5. Sau khi làm xong, yêu cầu AI đưa sơ đồ, bảng port/IP, lệnh, output pass/fail, giải thích lý do và các bước để tự dựng thủ công.

AI chỉ nên tuyên bố đã xác minh những phần có output kiểm chứng. Các bài cần GUI hoặc chưa được scripts hỗ trợ sẽ cần người học thao tác/kiểm tra thủ công. Không chạy self-test khi chưa đồng ý vì self-test tạo project tạm, bật node và có thể cấu hình thiết bị.

## Tài liệu liên quan

- [README tiếng Việt](../README.vi.md)
- [Hướng dẫn dựng lại tiếng Anh](REBUILD.md)
- [Inventory môi trường tham chiếu](../01_GNS3_ENVIRONMENT.md)
- [Chi tiết automation](../CCNA_AI_LAB_AUTOMATION.md)
- [Lệnh automation](../notes/automation-usage.md)
