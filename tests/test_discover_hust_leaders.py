import unittest
from discover_hust_leaders import parse
def group(role='校长',url='../info/1005/8.htm'):
    return f'<div class="tit">{role}</div><div class="names"><a href="{url}">示　例</a></div>'
class Tests(unittest.TestCase):
    def test_multirole(self):
        r=parse('<div class="ldlist">'+group()+group('党委副书记','')+'</div>')
        self.assertEqual(len(r),1);self.assertEqual(r[0]['roles'],['校长','党委副书记']);self.assertEqual(len(r[0]['profile_urls']),1)
    def test_external_url(self):
        self.assertEqual(parse('<div class="ldlist">'+group(url='https://example.org/a')+'</div>')[0]['profile_urls'],[])
    def test_outside(self):
        with self.assertRaises(ValueError):parse(group())
