import unittest
import pandas as pd
from src.quantforge.features.swing_hierarchy_engine_v03 import (
    SwingNode, promote_swings, detect_base_swings, confirmed_swings_as_of
)

class SwingHierarchyTests(unittest.TestCase):
    def node(self, i, price, polarity="HIGH", confirmed=None):
        t=pd.Timestamp("2026-01-01",tz="UTC")+pd.Timedelta(minutes=i)
        c=i+1 if confirmed is None else confirmed
        return SwingNode("BASE",polarity,i,t,float(price),c,t+pd.Timedelta(minutes=c-i))

    def test_high_promotion_requires_lower_immediate_flanks(self):
        nodes=[self.node(0,10),self.node(2,15),self.node(4,12),self.node(6,14),self.node(8,11)]
        result=promote_swings(nodes,target_tier="ST")
        self.assertEqual([x.index for x in result],[2,6])
        self.assertEqual(result[0].confirmed_index,5)

    def test_low_promotion_requires_higher_immediate_flanks(self):
        nodes=[self.node(0,10,"LOW"),self.node(2,5,"LOW"),self.node(4,8,"LOW")]
        result=promote_swings(nodes,target_tier="ST")
        self.assertEqual([x.index for x in result],[2])

    def test_confirmation_filter_prevents_lookahead(self):
        nodes=[self.node(0,10),self.node(2,15),self.node(4,12)]
        result=promote_swings(nodes,target_tier="ST")
        self.assertEqual(len(confirmed_swings_as_of(result,4)),0)
        self.assertEqual(len(confirmed_swings_as_of(result,5)),1)

    def test_base_pivot_available_after_right_hand_bar(self):
        times=pd.date_range("2026-01-01",periods=5,freq="min",tz="UTC")
        df=pd.DataFrame({"timestamp_utc":times,"high":[1,3,2,4,2],"low":[0,-1,0,-2,0]})
        highs,lows=detect_base_swings(df)
        self.assertEqual([x.index for x in highs],[1,3])
        self.assertEqual([x.confirmed_index for x in highs],[2,4])
        self.assertEqual([x.index for x in lows],[1,3])
        self.assertEqual([x.confirmed_index for x in lows],[2,4])

    def test_duplicate_timestamps_rejected(self):
        df=pd.DataFrame({"timestamp_utc":[pd.Timestamp("2026-01-01",tz="UTC")]*2,"high":[2,3],"low":[1,2]})
        with self.assertRaises(ValueError):
            detect_base_swings(df)

if __name__=="__main__":
    unittest.main()
