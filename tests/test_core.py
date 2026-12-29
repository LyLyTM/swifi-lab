import unittest
from fractions import Fraction as F

from swifi_lab import core


class TestSwifiCensus(unittest.TestCase):
    def test_tcp_is_59_percent_of_udp(self):
        self.assertEqual(core.tcp_udp_ratio(), F(6673, 11256))
        self.assertAlmostEqual(float(core.tcp_udp_ratio()), 0.5928, places=4)

    def test_udp_tcp_factor(self):
        self.assertAlmostEqual(float(core.udp_tcp_factor()), 1.6868, places=4)

    def test_uplink_asymmetry(self):
        r = core.uplink_ratios()
        self.assertEqual(r["vs_udp_down"], F(183, 469))
        self.assertAlmostEqual(float(r["vs_tcp_down"]), 0.6582, places=4)

    def test_mlo_baseline_reading(self):
        s = core.mlo_scenarios()
        self.assertEqual(s["factor"], F(1673, 1000))
        self.assertAlmostEqual(float(s["baseline_if_tcp_is_mlo"]), 398.86, places=2)

    def test_mlo_projection_near_udp(self):
        s = core.mlo_scenarios()
        self.assertAlmostEqual(float(s["mlo_if_tcp_is_baseline"]), 1116.39, places=2)
        self.assertAlmostEqual(float(s["mlo_over_udp"]), 0.9918, places=4)

    def test_data_plane_barely_used(self):
        u = core.data_plane_utilisation()
        self.assertAlmostEqual(float(u["udp"] * 100), 1.1256, places=4)
        self.assertAlmostEqual(float(u["headroom_udp"]), 88.84, places=2)

    def test_bits_per_clock(self):
        b = core.bits_per_clock()
        self.assertEqual(b["udp"], F(11256, 2500))
        self.assertAlmostEqual(float(b["tcp"]), 2.6692, places=4)
        self.assertAlmostEqual(float(b["uplink"]), 1.7568, places=4)

    def test_bdp_tcp(self):
        self.assertAlmostEqual(
            float(core.bandwidth_delay_product_kb()), 262.75, places=2)

    def test_bdp_udp(self):
        self.assertAlmostEqual(
            float(core.bandwidth_delay_product_kb(core.UDP_DOWN)), 443.21, places=2)

    def test_packets_per_second_udp(self):
        self.assertEqual(core.packets_per_second(core.UDP_DOWN), F(93800))

    def test_packets_in_flight(self):
        self.assertAlmostEqual(
            float(core.packets_in_flight(core.UDP_DOWN)), 295.47, places=2)
        self.assertAlmostEqual(
            float(core.packets_in_flight(core.TCP_DOWN)), 175.17, places=2)

    def test_qam_bits(self):
        self.assertEqual(core.qam_bits_per_symbol(), 12)
        self.assertEqual(core.qam_bits_per_symbol(64), 6)

    def test_implied_symbol_rate(self):
        self.assertEqual(core.implied_symbol_rate_mbaud(), F(469, 5))  # 93.8

    def test_duplication_halves_goodput(self):
        self.assertEqual(core.duplication_goodput(), core.TCP_DOWN / 2)

    def test_rounding_interval_tight(self):
        lo, hi = core.tcp_udp_ratio_interval()
        self.assertLess(float(hi - lo), 0.0002)
        self.assertLess(lo, core.tcp_udp_ratio())
        self.assertLess(core.tcp_udp_ratio(), hi)

    def test_phy_generations(self):
        self.assertEqual(len(core.PHY_GENERATIONS), 7)


if __name__ == "__main__":
    unittest.main()
