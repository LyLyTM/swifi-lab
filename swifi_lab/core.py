"""Exact-arithmetic census of the SWiFi abstract (arXiv:2612.44380).

SWiFi is an open-source dual-band MLO Wi-Fi 8 system on one AMD
RFSoC 4x2 board, compiled from a Rust specification by Siderix.
This module does not reproduce the hardware; it formalises what the
abstract reports with fractions.Fraction and separates derivable
bounds, toy models, and quantities the abstract does not state.
"""
from fractions import Fraction as F

# --- Reported numbers (abstract, submitted 28/12/2026) ---
UDP_DOWN = F(11256, 10)      # Mb/s, WPA3 4096-QAM, commercial Wi-Fi 7 phone
TCP_DOWN = F(6673, 10)       # Mb/s
UPLINK = F(4392, 10)         # Mb/s (protocol not stated)
MLO_GAIN = F(673, 1000)      # +67.3% NLOS TCP gain, dual-band STR MLO
RTT_MS = F(315, 100)         # 3.15 ms loaded round-trip time
CLOCK_MHZ = F(250)           # FPGA fabric clock
DATA_PLANE_GBE = F(100)      # CPU-bypass 100 GbE data plane
QAM_ORDER = 4096             # 4096-QAM downlink
PHY_GENERATIONS = ("a", "b", "g", "n", "ax", "be", "bn")  # + 802.11bf CSI


def tcp_udp_ratio():
    """TCP downlink as a fraction of UDP downlink."""
    return TCP_DOWN / UDP_DOWN


def udp_tcp_factor():
    return UDP_DOWN / TCP_DOWN


def uplink_ratios():
    return {"vs_udp_down": UPLINK / UDP_DOWN, "vs_tcp_down": UPLINK / TCP_DOWN}


def mlo_scenarios():
    """The abstract never says which TCP number the +67.3% applies to.

    If 667.3 Mb/s is the MLO result, the single-link NLOS baseline was
    ~398.9 Mb/s. If 667.3 is the baseline, MLO reaches ~1116.4 Mb/s,
    which is 99.18% of the headline UDP number -- a coincidence the
    abstract does not comment on, and the two readings differ by the
    full 1.673x factor.
    """
    factor = 1 + MLO_GAIN
    return {
        "factor": factor,
        "baseline_if_tcp_is_mlo": TCP_DOWN / factor,
        "mlo_if_tcp_is_baseline": TCP_DOWN * factor,
        "mlo_over_udp": TCP_DOWN * factor / UDP_DOWN,
    }


def data_plane_utilisation():
    """Share of the 100 GbE data plane the air interface actually uses."""
    cap = DATA_PLANE_GBE * 1000  # Mb/s
    return {"udp": UDP_DOWN / cap, "tcp": TCP_DOWN / cap,
            "headroom_udp": cap / UDP_DOWN}


def bits_per_clock():
    """Throughput per FPGA clock cycle at 250 MHz (Mb/s / MHz = bit/cycle)."""
    return {"udp": UDP_DOWN / CLOCK_MHZ, "tcp": TCP_DOWN / CLOCK_MHZ,
            "uplink": UPLINK / CLOCK_MHZ}


def bandwidth_delay_product_kb(rate_mbps=TCP_DOWN, rtt_ms=RTT_MS):
    """Bytes in flight needed to saturate `rate` at the loaded RTT."""
    return rate_mbps * rtt_ms / 1000 * 125  # Mbit -> KB


def packets_per_second(rate_mbps, packet_bytes=1500):
    """Toy: packet rate if every packet were a full 1500-byte MTU frame."""
    return rate_mbps * 10**6 / (packet_bytes * 8)


def packets_in_flight(rate_mbps, packet_bytes=1500):
    """Toy: MTU packets in flight during one loaded RTT."""
    return packets_per_second(rate_mbps, packet_bytes) * RTT_MS / 1000


def qam_bits_per_symbol(order=QAM_ORDER):
    bits = 0
    while (1 << bits) < order:
        bits += 1
    assert (1 << bits) == order
    return bits


def implied_symbol_rate_mbaud(rate_mbps=UDP_DOWN):
    """Toy lower bound: symbol rate if one uncoded 4096-QAM stream
    carried the whole UDP goodput (12 bit/symbol, no overhead)."""
    return rate_mbps / qam_bits_per_symbol()


def duplication_goodput(rate_mbps=TCP_DOWN, links=2):
    """Toy: UHR-DUP sends each packet on every link, so unique-packet
    goodput is at most rate/links when links are equal -- the price of
    zero-blackout failover, which the abstract reports without a
    trial count or a measured goodput under duplication."""
    return rate_mbps / links


def rounding_interval(value, decimals=1):
    """Interval a value rounded to `decimals` places must lie in."""
    half = F(1, 2 * 10**decimals)
    return (value - half, value + half)


def tcp_udp_ratio_interval():
    lo = rounding_interval(TCP_DOWN)[0] / rounding_interval(UDP_DOWN)[1]
    hi = rounding_interval(TCP_DOWN)[1] / rounding_interval(UDP_DOWN)[0]
    return (lo, hi)
