# CCNA GNS3 AI Lab

## Repo này giúp gì?

Đây là bộ công cụ để AI cùng người học thực hiện một bài lab CCNA theo quy trình:

1. Người học đưa mục tiêu hoặc đề bài lab cho ChatGPT.
2. AI đọc tài liệu trong repo, lập sơ đồ thiết bị, cổng kết nối, VLAN, địa chỉ IP và danh sách bước kiểm tra.
3. Nếu người học yêu cầu thực hiện và đã cấp quyền RDC/MCP, AI dùng scripts trên Rocky Linux để tạo project, thêm thiết bị, nối link, cấu hình CLI và kiểm tra trạng thái qua GNS3.
4. AI báo rõ kết quả nào đã kiểm tra được, kết quả nào chưa xác nhận, rồi giải thích cấu hình và hướng dẫn người học tự dựng lại.

Mục tiêu là để AI làm phần dựng và kiểm tra lab trong phạm vi công cụ hỗ trợ, sau đó người học có thể tập làm lại thủ công. Repo không thay thế việc hiểu kiến thức mạng; phần giải thích và bước thực hành lại là một phần của quy trình học.

## Kiến trúc

```text
Người học ↔ ChatGPT / AI
              │ RDC/MCP (kết nối ngoài repo)
              ▼
       Rocky Linux 10.3
       scripts Python
              │ GNS3 REST API + Telnet
              ▼
       GNS3 VM 2.2.63
       Main server / QEMU
              ▲
              │ kết nối remote server
       GNS3 Desktop trên Windows
       giao diện trực quan
```

- **GNS3 VM** là Main server và nơi chạy QEMU appliance.
- **GNS3 Desktop** là client trực quan. Trong cấu hình tham chiếu, VM được khởi động riêng trong VMware; Desktop kết nối tới VM như remote server.
- **Rocky Linux** là máy automation bên ngoài GNS3. Scripts gọi REST API và Telnet tới GNS3 VM.
- **RDC/MCP** cho phép AI truy cập Rocky theo quyền người dùng đã cấp. Cần kết nối Remote Desktop Commander trong ChatGPT và cài/ghép nối agent trên Rocky; chỉ cấu hình một phía là chưa đủ. Xem [hướng dẫn dựng lại](docs/REBUILD.vi.md). Thông tin đăng nhập không nằm trong repo.

## AI sẽ làm gì khi được giao bài lab?

AI nên đọc [`AGENTS.md`](AGENTS.md), [`01_GNS3_ENVIRONMENT.md`](01_GNS3_ENVIRONMENT.md), [`CCNA_AI_LAB_AUTOMATION.md`](CCNA_AI_LAB_AUTOMATION.md) và [`notes/automation-usage.md`](notes/automation-usage.md). Sau đó:

- Phân tích yêu cầu và nêu các giả định cần thiết.
- Lập trước bảng thiết bị, interface, kết nối, VLAN, địa chỉ IP và tiêu chí pass/fail.
- Kiểm tra GNS3 Main server và template ID hiện có; template ID trong file mẫu có thể khác trên máy khác.
- Dùng scripts từ Rocky để dựng lab trên GNS3 VM, chạy lệnh cấu hình và thu kết quả kiểm tra.
- Giải thích output, lỗi, nguyên nhân và cách sửa.
- Đưa lại sơ đồ, bảng port/IP, các lệnh và trình tự để người học tự làm lại.

Ví dụ yêu cầu cho AI:

> Đọc AGENTS.md và các tài liệu môi trường trước. Hãy phân tích đề lab sau, lập topology và bảng địa chỉ trước khi thay đổi GNS3. Sau khi tôi yêu cầu thực hiện, dùng Rocky qua RDC để tạo một project mới bằng scripts. Kiểm tra cấu hình bằng lệnh show/ping phù hợp, báo output thực tế, rồi hướng dẫn tôi dựng lại thủ công. Không xóa hay sửa project có sẵn.

### Giới hạn cần biết

Repo cung cấp các khối automation cho vòng đời project/node/link và điều khiển CLI của IOSv, IOSvL2, VPCS và Linux Core. AI cần căn cứ vào scripts, cấu hình GNS3 và đề bài thực tế; không nên khẳng định một lab đúng nếu chưa có output kiểm chứng.

Một số thiết bị, lệnh, bài kiểm tra riêng hoặc tác vụ chỉ thao tác bằng GUI có thể chưa được tự động hóa. Windows 7 là endpoint GUI thao tác thủ công. Self-test cũng tạo project và chạy node; chỉ chạy khi người học yêu cầu hoặc chấp thuận việc dùng tài nguyên. AI phải báo phần nào đã kiểm tra, phần nào cần người học xác minh thêm.

## IP tham chiếu của lab hiện tại

Các IP dưới đây mô tả môi trường gốc, không phải giá trị áp dụng cho mọi người. Máy mới cần thay bằng IP tương ứng của mạng VMware/GNS3 của họ.

| IP tham chiếu | Máy/interface | Vai trò |
|---|---|---|
| `192.168.227.1/24` | Windows host-only adapter | Đầu host của mạng quản trị |
| `192.168.227.10/24` | Rocky `ens224` | Mạng quản trị GNS3; không đặt default route |
| `192.168.227.128/24` | GNS3 VM | GNS3 API, Telnet console host, Desktop Main server |
| `192.168.255.129/24` | Rocky `ens160` | VMware NAT/Internet và default route |

GNS3 API và Telnet console hướng tới GNS3 VM `192.168.227.128`, không phải Rocky. Bảng chi tiết nằm trong [`01_GNS3_ENVIRONMENT.md`](01_GNS3_ENVIRONMENT.md).

## Thiết bị trong baseline

- Cisco IOSv router 15.9(3)M12.
- Cisco IOSvL2 switch Layer 2, image năm 2020; có một số tính năng Layer 3 như SVI và inter-VLAN routing. Chi tiết theo [tài liệu Cisco](https://developer.cisco.com/docs/modeling-labs/iosvl2/).
- VPCS, Linux Core 4.7.7 và Windows 7 (GUI thủ công).

Chủ lab cho biết các image IOSv/IOSvL2 tham chiếu lấy từ Cisco Modeling Labs Free 2.10. Repo không chứa image Cisco/Windows. Người dùng tự cung cấp file image theo điều khoản sử dụng phù hợp. File `.gns3a` là template/manifest, không phải image hệ điều hành.

## Dùng repo trên máy mới

Đọc [`docs/REBUILD.vi.md`](docs/REBUILD.vi.md) để cài GNS3/VMware/Rocky, cấu hình mạng và RDC. Hướng dẫn tiếng Anh đầy đủ hơn ở [`docs/REBUILD.md`](docs/REBUILD.md).

Để AI thật sự dựng được lab, người dùng cần cho ChatGPT đọc được repo (kết nối GitHub hoặc cung cấp các file hướng dẫn), kết nối RDC trong ChatGPT và cài/authorize agent trên Rocky, bật Rocky và GNS3 VM, cài image hợp lệ vào GNS3 VM, đồng thời điền cấu hình `configs/gns3.env` trên Rocky. Chỉ chia sẻ quyền/thiết bị RDC trong phạm vi người dùng chủ động cho phép.

Tóm tắt các file:

- [`AGENTS.md`](AGENTS.md): chỉ dẫn cho AI mới không có lịch sử chat.
- [`01_GNS3_ENVIRONMENT.md`](01_GNS3_ENVIRONMENT.md): inventory và IP của môi trường tham chiếu.
- [`CCNA_AI_LAB_AUTOMATION.md`](CCNA_AI_LAB_AUTOMATION.md): kiến trúc và chi tiết scripts.
- [`notes/automation-usage.md`](notes/automation-usage.md): lệnh thường dùng.
- `scripts/` và `lib/`: automation Python trên Rocky.
- `configs/gns3.env.example`: file mẫu cấu hình API, console và template ID.

Trên Rocky tạo `configs/gns3.env` từ file mẫu, rồi thay IP và template ID theo GNS3 server đích. File thật bị `.gitignore` loại khỏi Git; không commit password, token, key hoặc thông tin RDC.

## License và tài sản bên thứ ba

MIT License chỉ áp dụng cho code và tài liệu gốc của repo. Không bao gồm image Cisco/Microsoft, appliance file của bên thứ ba, nhãn hiệu hay quyền sử dụng sản phẩm của họ. Xem [`LICENSE`](LICENSE).
