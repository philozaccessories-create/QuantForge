import unittest
import pandas as pd
from market_structure_event_engine_v01 import detect_bos_mss, link_cisd_to_mss

class StructureEventTests(unittest.TestCase):
    def make_data(self, closes):
        idx=pd.date_range("2026-01-01",periods=len(closes),freq="1h",tz="UTC")
        opens=[closes[0]]+list(closes[:-1])
        return pd.DataFrame({"open":opens,"high":[max(o,c)+.2 for o,c in zip(opens,closes)],
          "low":[min(o,c)-.2 for o,c in zip(opens,closes)],"close":closes},index=idx)
    def pivots(self,state):
        idx=pd.date_range("2025-12-31",periods=4,freq="1h",tz="UTC")
        values=[(90.,"high","LH"),(80.,"low","LL"),(85.,"high","LH"),(75.,"low","LL")] if state=="bearish" else [(90.,"high","HH"),(80.,"low","HL"),(95.,"high","HH"),(85.,"low","HL")]
        return pd.DataFrame([{"pivot_time":idx[i],"confirmed_at":idx[i],"price":p,"type":k,"level":"short_term","classification":c} for i,(p,k,c) in enumerate(values)])
    def test_bullish_mss(self):
        _,m=detect_bos_mss(self.make_data([84.,86.]),{"pivots":self.pivots("bearish")},timeframe_duration="1h")
        self.assertEqual(len(m),1); self.assertEqual(m.iloc[0]["event_type"],"MSS"); self.assertEqual(m.iloc[0]["direction"],"bullish")
    def test_bullish_bos(self):
        b,m=detect_bos_mss(self.make_data([94.,96.]),{"pivots":self.pivots("bullish")},timeframe_duration="1h")
        self.assertEqual(len(b),1); self.assertTrue(m.empty); self.assertEqual(b.iloc[0]["event_type"],"BOS")
    def test_bearish_mss(self):
        _,m=detect_bos_mss(self.make_data([86.,84.]),{"pivots":self.pivots("bullish")},timeframe_duration="1h")
        self.assertEqual(len(m),1); self.assertEqual(m.iloc[0]["direction"],"bearish")
    def test_cisd_confirms_mss_only_if_available_before_close(self):
        c=pd.DataFrame([{"event_time":pd.Timestamp("2026-01-01",tz="UTC"),"available_at":pd.Timestamp("2026-01-01 00:05",tz="UTC"),"direction":"bullish","reference_price":84.5}])
        m=pd.DataFrame([{"event_time":pd.Timestamp("2026-01-01",tz="UTC"),"available_at":pd.Timestamp("2026-01-01 01:00",tz="UTC"),"direction":"bullish","broken_price":85.}])
        self.assertEqual(len(link_cisd_to_mss(c,m,ltf_duration="5min")),1)
        c.loc[0,"available_at"]=pd.Timestamp("2026-01-01 01:05",tz="UTC")
        self.assertTrue(link_cisd_to_mss(c,m,ltf_duration="5min").empty)

if __name__=="__main__": unittest.main()
