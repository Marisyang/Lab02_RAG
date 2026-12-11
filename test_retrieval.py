import unittest
from retrieval import Retriever
class TestSearch(unittest.TestCase):
    def setUp(self): self.r=Retriever()
    def test_modes_and_subject(self):
        for mode in ('bm25','vector','graph','hybrid','no_graph','no_vector'):
            found=self.r.search('视觉层级',mode,3,'数字媒体设计基础')
            self.assertTrue(found,mode); self.assertTrue(all(x['course']=='数字媒体设计基础' for x in found))
    def test_empty_and_invalid(self):
        self.assertEqual(self.r.search(' '),[])
        with self.assertRaises(ValueError): self.r.search('测试','unknown')
    def test_graph_connects_prerequisite(self):
        found=self.r.search('按钮外观提示操作','graph',5,'数字媒体设计基础')
        self.assertIn('my_affordance',[x['node_id'] for x in found])
if __name__=='__main__': unittest.main()
