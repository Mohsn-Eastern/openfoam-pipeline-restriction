import json
import math
import tempfile
import unittest
from pathlib import Path
from src.generate_yang_mesh import generate

class TestMeshGenerator(unittest.TestCase):
    def test_d1_geometry_source_and_faces(self):
        with tempfile.TemporaryDirectory() as td:
            m=generate("D1",td)
            self.assertAlmostEqual(m["D_m"], 0.01905)
            self.assertAlmostEqual(m["d_m"], 0.0127)
            self.assertAlmostEqual(m["restriction_start_m"], 0.381)
            self.assertAlmostEqual(m["restriction_end_m"], 0.5842)
            self.assertEqual(m["mesh"]["n_blocks"], 23) # 9 upstream + 5 throat + 9 downstream
            self.assertEqual(m["mesh"]["n_inlet_faces_block_level"],9)
            self.assertEqual(m["mesh"]["n_outlet_faces_block_level"],9)
            self.assertIn("defaultPatch",Path(td,"system","blockMeshDict").read_text())
    def test_parameterization(self):
        with tempfile.TemporaryDirectory() as td:
            m=generate("D2",td,"medium")
            self.assertAlmostEqual(m["d_m"],0.34*0.0254)
            self.assertGreater(m["mesh"]["n_cells_nominal"],200000)
    def test_invalid_case(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError): generate("INVALID",td)

if __name__=="__main__":unittest.main()
