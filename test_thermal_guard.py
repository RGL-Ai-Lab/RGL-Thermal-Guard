import unittest
from thermal_guard import parse_thermal
class TestThermal(unittest.TestCase):
    def test_normal(self): self.assertFalse(parse_thermal("No thermal warning level has been recorded\nCPU_Speed_Limit = 100"))
    def test_limit(self): self.assertTrue(parse_thermal("CPU_Speed_Limit = 79"))
    def test_warning(self): self.assertTrue(parse_thermal("Thermal warning level = 1"))
    def test_boundary(self): self.assertFalse(parse_thermal("CPU Speed Limit = 80"))
if __name__=="__main__": unittest.main()
