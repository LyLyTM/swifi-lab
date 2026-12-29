# swifi-lab

Census và kiểm chứng nội bộ số liệu abstract **SWiFi: An Open-Source
Wi-Fi 8 System Compiled with Siderix** (arXiv:2612.44380, nộp
28/12/2026; Wuqiong Zhao, Xinyu Zhang). Lab này **không tái lập phần
cứng gốc**; nó hình thức hoá những gì abstract công bố bằng số học
chính xác (`fractions.Fraction`, thư viện chuẩn thuần), tách rõ chặn
suy ra được, mô hình đồ chơi, và điều abstract không nêu.

## Số liệu abstract dùng ở đây

- Hệ Wi-Fi 8 hai băng MLO mã nguồn mở trên **một board AMD RFSoC 4x2**
  + front-end direct-RF ngoài, biên dịch từ một đặc tả Rust thực thi
  được bằng Siderix: PHY 802.11a/b/g/n/ax/be và P802.11bn, low-MAC tự
  chủ, data plane **100 GbE** bypass CPU, mã hoá WPA3 inline, xuất CSI
  802.11bf; ARM Linux chạy điều khiển và DSP cảm biến.
- Fabric chạy **250 MHz**, phục vụ một smartphone Wi-Fi 7 thương mại
  không sửa đổi qua không khí: **1.125,6 Mb/s** UDP xuống (WPA3,
  4096-QAM), **667,3 Mb/s** TCP xuống, **439,2 Mb/s** lên.
- MLO STR hai băng đồng thời cho **+67,3%** TCP NLOS; failover nhân bản
  gói UHR-DUP "zero-blackout"; RTT tải **3,15 ms**; ISAC trực tiếp.
- Abstract không nêu: khoảng cách/môi trường đo từng con số, băng tần
  và độ rộng kênh, số spatial stream, MCS của uplink/TCP, số luồng
  TCP, baseline đơn liên kết của +67,3% có phải 667,3 hay không, số
  lượt thử failover, công suất tiêu thụ, hay tỉ lệ lỗi gói.

## Phát hiện chính

1. **TCP chỉ đạt 59,28% UDP** (6673/11256): khoảng trống 40,72% giữa
   hai giao thức trên cùng một liên kết là con số lớn nhất abstract
   không giải thích. Sau làm tròn, tỉ lệ vẫn nằm trong khoảng rộng
   dưới 0,02 điểm phần trăm nên đây không phải nhiễu báo cáo. Nếu
   nguyên nhân là một luồng TCP bị giới hạn bởi cửa sổ/RTT thì
   3,15 ms hàm ý cửa sổ hiệu dụng chỉ ~263 KB (phát hiện 5).
2. **+67,3% MLO không gắn được vào con số nào**: nếu 667,3 Mb/s là kết
   quả MLO thì baseline NLOS đơn liên kết là ~398,9 Mb/s; nếu 667,3
   là baseline thì MLO đạt ~1.116,4 Mb/s — bằng **99,18%** con số UDP
   tiêu đề. Hai cách đọc chênh nhau đúng hệ số 1,673×, và abstract
   không nói 667,3 đo trong điều kiện LOS hay NLOS, một hay hai băng.
3. **Data plane 100 GbE chỉ dùng 1,13%**: UDP tiêu đề chiếm 1,1256%
   dung lượng data plane, dư địa **88,8×**. Nút thắt của hệ là giao
   diện không khí và chiếc điện thoại Wi-Fi 7, không phải fabric —
   con số 100 GbE là năng lực kiến trúc, không phải thông lượng đo.
4. **Bất đối xứng lên/xuống**: uplink 439,2 Mb/s chỉ bằng 39,02% UDP
   xuống và 65,82% TCP xuống; abstract không nêu giao thức uplink
   (UDP hay TCP) nên không so cùng loại được với một trong hai con số xuống.
5. **BDP ở RTT tải 3,15 ms**: giữ bão hoà TCP cần ~262,7 KB đang bay,
   UDP ~443,2 KB. Đồ chơi gói 1.500 B: UDP 93.800 gói/giây với ~295
   gói đang bay mỗi RTT, TCP 55.608 gói/giây với ~175 gói — ngân sách
   đệm/cửa sổ tối thiểu mà abstract không bàn.
6. **4,50 bit mỗi chu kỳ clock**: ở 250 MHz, UDP tương đương 4,5024
   bit/chu kỳ, TCP 2,6692, uplink 1,7568 — fabric không cần xử lý
   rộng theo chu kỳ; độ rộng thật do PHY quyết định, abstract không
   nêu.
7. **Đồ chơi 4096-QAM và UHR-DUP**: 4096-QAM mang 12 bit/symbol nên
   một luồng không mã hoá cần tối thiểu 93,8 Mbaud cho UDP tiêu đề
   (chưa tính overhead/mã hoá — số stream và độ rộng kênh thật bị
   giấu). Nhân bản gói trên hai băng bằng nhau chặn goodput duy nhất
   ở một nửa tốc độ liên kết (333,65 Mb/s theo tốc độ TCP) — cái giá
   của "zero-blackout", mà abstract báo cáo không kèm số lượt thử
   hay goodput đo dưới nhân bản.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 16 test
python3 benchmarks/run_benchmarks.py       # 7 bảng census
```

## English summary

Exact-arithmetic census of the SWiFi abstract (arXiv:2612.44380): an
open-source dual-band MLO Wi-Fi 8 system on one AMD RFSoC 4x2 at
250 MHz serving an unmodified Wi-Fi 7 phone at 1125.6 Mb/s UDP /
667.3 Mb/s TCP downlink and 439.2 Mb/s uplink. TCP reaches only
59.28% of UDP, the +67.3% NLOS MLO gain cannot be attached to either
reading of the 667.3 figure (baseline ~398.9 or projection ~1116.4
Mb/s, the latter 99.18% of the UDP headline), and the 100 GbE data
plane is 1.13% utilised. Toy BDP, packet-rate, QAM symbol-rate, and
packet-duplication models included; standard library only.
