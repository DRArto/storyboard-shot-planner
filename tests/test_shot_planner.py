import unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]))
from shot_planner import plan,to_srt
class T(unittest.TestCase):
    def test_times_sum_to_duration(self):
        s,_=plan(["one two three","four five six seven"],duration=20); self.assertAlmostEqual(s[-1]["end"],20,delta=0.1)
    def test_chunks(self):
        s,_=plan(["word "*10]*6,duration=30,chunk=10); self.assertGreaterEqual(max(x["chunk"] for x in s),2)
    def test_srt(self): self.assertIn("-->",to_srt(plan(["hello world"],10)[0]))
if __name__=="__main__": unittest.main()
