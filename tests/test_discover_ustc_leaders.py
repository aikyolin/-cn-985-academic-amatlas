import unittest
from discover_ustc_leaders import parse
def row(url='../info/1007/1234.htm', role='校长', name='示　例'):
    return f'<tr><td></td><td class="STYLE3"><strong>{role}</strong></td><td><a href="{url}">{name}</a></td></tr>'
class DiscoveryTests(unittest.TestCase):
    def test_row(self):
        self.assertEqual(parse(row())[0]['name'],'示例')
    def test_duplicate(self):
        self.assertEqual(len(parse(row()+row())),1)
    def test_conflicting(self):
        with self.assertRaises(ValueError):parse(row()+row(role='党委书记'))
    def test_external(self):
        with self.assertRaises(ValueError):parse(row('https://example.com/info/1007/1.htm'))
    def test_empty(self):
        with self.assertRaises(ValueError):parse('访问受限')
