"""Print the 7 census tables for the SWiFi abstract."""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from swifi_lab import core  # noqa: E402


def show(title, rows):
    print(f"\n== {title} ==")
    for name, value in rows:
        print(f"  {name}: {value}")


def pct(fr):
    return f"{float(fr) * 100:.2f}%"


show("1. Headline rates and ratios", [
    ("UDP down", f"{float(core.UDP_DOWN)} Mb/s"),
    ("TCP down", f"{float(core.TCP_DOWN)} Mb/s = {pct(core.tcp_udp_ratio())} of UDP"),
    ("uplink", f"{float(core.UPLINK)} Mb/s = {pct(core.uplink_ratios()['vs_udp_down'])} of UDP down"),
    ("UDP/TCP factor", f"{float(core.udp_tcp_factor()):.4f}x"),
])
s = core.mlo_scenarios()
show("2. MLO +67.3% NLOS TCP gain: two readings", [
    ("factor", f"{float(s['factor'])}x"),
    ("if 667.3 is MLO result, baseline", f"{float(s['baseline_if_tcp_is_mlo']):.1f} Mb/s"),
    ("if 667.3 is baseline, MLO", f"{float(s['mlo_if_tcp_is_baseline']):.1f} Mb/s"),
    ("projected MLO / UDP headline", pct(s["mlo_over_udp"])),
])
u = core.data_plane_utilisation()
show("3. 100 GbE data plane utilisation", [
    ("UDP", pct(u["udp"])), ("TCP", pct(u["tcp"])),
    ("headroom vs UDP", f"{float(u['headroom_udp']):.1f}x"),
])
b = core.bits_per_clock()
show("4. Bits per FPGA clock at 250 MHz", [
    (k, f"{float(v):.4f} bit/cycle") for k, v in b.items()
])
show("5. Bandwidth-delay product at 3.15 ms loaded RTT", [
    ("UDP", f"{float(core.bandwidth_delay_product_kb(core.UDP_DOWN)):.1f} KB in flight"),
    ("TCP", f"{float(core.bandwidth_delay_product_kb()):.1f} KB in flight"),
    ("uplink", f"{float(core.bandwidth_delay_product_kb(core.UPLINK)):.1f} KB in flight"),
])
show("6. Toy MTU packet rates (1500 B frames)", [
    ("UDP pps", f"{float(core.packets_per_second(core.UDP_DOWN)):,.0f}"),
    ("TCP pps", f"{float(core.packets_per_second(core.TCP_DOWN)):,.0f}"),
    ("UDP packets in flight per RTT", f"{float(core.packets_in_flight(core.UDP_DOWN)):.1f}"),
    ("TCP packets in flight per RTT", f"{float(core.packets_in_flight(core.TCP_DOWN)):.1f}"),
])
show("7. Modulation and duplication toys", [
    ("4096-QAM", f"{core.qam_bits_per_symbol()} bit/symbol"),
    ("implied single-stream symbol rate for UDP", f"{float(core.implied_symbol_rate_mbaud())} Mbaud (uncoded, no overhead)"),
    ("UHR-DUP goodput ceiling, 2 equal links at TCP rate", f"{float(core.duplication_goodput())} Mb/s"),
    ("PHY generations compiled", f"{len(core.PHY_GENERATIONS)} (802.11 a/b/g/n/ax/be/bn) + 802.11bf CSI"),
])
