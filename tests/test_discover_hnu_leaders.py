import unittest
from discover_hnu_leaders import parse
def row(role='校长',url='../info/1038/1.htm'):
    return f'<tr><td><strong>{role}</strong><br>附注</td><td><a href="{url}">示 &nbsp;例</a></td></tr>'
class Tests(unittest.TestCase):
    def test_dedupe(self):
        r=parse('<table>'+row()+row('党委副书记')+'</table>')
        self.assertEqual(len(r),1);self.assertEqual(r[0]['roles'],['校长','党委副书记']);self.assertEqual(len(r[0]['profile_urls']),1)
    def test_external(self):
        with self.assertRaises(ValueError):parse(row(url='https://example.org/info/1038/1.htm'))
    def test_unknown_role(self):
        with self.assertRaises(ValueError):parse(row('历任领导'))
