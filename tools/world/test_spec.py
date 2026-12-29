import copy, unittest
from pathlib import Path
from spec import load,validate
class WorldSpec(unittest.TestCase):
    def setUp(self):
        self.spec=load(Path(__file__).parents[2]/"examples/worlds/courtyard.json")
    def test_valid(self):
        self.assertEqual(validate(self.spec)["id"],"courtyard-benchmark")
    def test_fail_closed(self):
        for change in ({"id":"../x"},{"size":[float("inf"),5]},{"spawn":[-17,1]},{"rights":{}},{"benches":[[17,1]]},{"cameras":[]},{"seed":True}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(self.spec|change)
    def test_duplicates_and_overlap(self):
        for buildings in ([self.spec["buildings"][0]]*2, self.spec["buildings"]+[self.spec["buildings"][0]|{"id":"overlap"}]):
            with self.assertRaises(ValueError):
                validate(self.spec|{"buildings":buildings})
if __name__=="__main__":unittest.main()
