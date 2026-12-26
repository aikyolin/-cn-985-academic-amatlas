import unittest
from discover_jlu_leaders import parse
def row(name='张　希',role='校长、党委副书记',url='../info/1155/1.htm'):
    return f'<li><a href="{url}">{name}\t{role}</a></li>'
class Tests(unittest.TestCase):
    def test_name_and_roles(self):
        r=parse('<ul class="list fl">'+row()+row()+'</ul>')
        self.assertEqual(len(r),1);self.assertEqual(r[0]['name'],'张希');self.assertEqual(r[0]['role'],'校长、党委副书记')
    def test_external(self):
        with self.assertRaises(ValueError):parse('<ul class="list fl">'+row(url='https://example.com/info/1155/1.htm')+'</ul>')
    def test_outside(self):
        with self.assertRaises(ValueError):parse(row())
