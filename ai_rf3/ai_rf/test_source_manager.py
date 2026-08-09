import unittest

from acquisition.source_manager import SourceManager


class SourceManagerTests(unittest.TestCase):
    def test_demo_mode_uses_signal_generator(self) -> None:
        manager = SourceManager(mode="demo")
        source = manager.get_source()
        self.assertEqual(manager.mode, "demo")
        self.assertEqual(manager.source_name, "SignalGenerator")
        self.assertEqual(source.name, "SignalGenerator")

    def test_live_mode_switches_to_usrp_source(self) -> None:
        manager = SourceManager(mode="demo")
        source = manager.set_mode("live")
        self.assertEqual(manager.mode, "live")
        self.assertEqual(manager.source_name, "USRP X310")
        self.assertEqual(source.name, "USRP X310")


if __name__ == "__main__":
    unittest.main()
