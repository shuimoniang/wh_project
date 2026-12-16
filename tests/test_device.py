import sys
import unittest
from unittest.mock import Mock, patch

from scripts.smoke_models import device_info, calculator


class DeviceTests(unittest.TestCase):
    def test_cpu_legacy(self):
        self.assertEqual(device_info("mace", "cpu"), {})
        with self.assertRaises(ValueError):
            calculator("mace", None, "fastatomstruct", "cuda")

    def test_ambiguous_allocation(self):
        torch = Mock()
        torch.cuda.is_available.return_value = True
        with patch.dict(sys.modules, torch=torch):
            for count in (0, 2):
                torch.cuda.device_count.return_value = count
                with self.assertRaises(RuntimeError):
                    device_info("chgnet", "cuda")

    def test_reject_cpu_fallback(self):
        with patch("scripts.smoke_models.build_calculator") as factory:
            factory.return_value.model.parameters.return_value = iter([Mock(is_cuda=False)])
            with self.assertRaises(RuntimeError):
                calculator("chgnet", None, device="cuda")
