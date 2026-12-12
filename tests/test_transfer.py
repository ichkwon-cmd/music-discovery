import unittest,csv,io
from transfer import export_text,export_csv,search_links
class TransferTests(unittest.TestCase):
    def test_text(self):
        self.assertEqual(export_text([('Artist','Song')]),'Artist - Song\n')
    def test_csv(self):
        self.assertEqual(list(csv.reader(io.StringIO(export_csv([('가수','곡, 제목')])))),[['Artist','Title'],['가수','곡, 제목']])
    def test_links(self):
        links=search_links('A & B','Song')
        self.assertEqual(len(links),5)
        self.assertTrue(all(u.startswith('https://') and '%26' in u for u in links.values()))
if __name__=='__main__': unittest.main()
