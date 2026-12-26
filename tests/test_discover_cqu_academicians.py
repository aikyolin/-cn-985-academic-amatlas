import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from discover_cqu_academicians import parse
class TestRoster(unittest.TestCase):
    def test_candidate(self):
        s='<a class="inner" href="../../info/1231/123.htm"><h4 class="tit">王 树新</h4></a>'
        self.assertEqual(parse(s)[0]['name'],'王树新')
        self.assertEqual(len(parse(s+s)),1)
    def test_wrong_host(self):
        with self.assertRaises(ValueError):parse('<a class="inner" href="https://example.com/info/1231/1.htm"><h4 class="tit">张三</h4></a>')
    def test_no_heading(self):
        with self.assertRaises(ValueError):parse('<a class="inner" href="../../info/1231/3.htm">张三</a>')
if __name__=='__main__':unittest.main()
