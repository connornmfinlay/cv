import pathlib
import sys
import unittest

sys.path[:0] = [str(pathlib.Path(__file__).parent), str(pathlib.Path(__file__).parent.parent)]

import check

import build

ME = 'me@example.com'


class PrivateDetails(unittest.TestCase):
    def test_catches_private_details(self):
        for text in ('call +972 50 000 0000', 'call 07000 000000', 'AB1 2CD', '12 Some Crescent', 'other@example.com'):
            self.assertTrue(check.private_details(text, ME), text)

    def test_allows_normal_text(self):
        for text in (ME, 'August 2023 to October 2026', 'https://example.com/in/name-40669121b/', '3 years'):
            self.assertEqual(check.private_details(text, ME), [], text)

    def test_blocklist_does_not_reveal_the_word(self):
        found = check.private_details('I worked at Acme', ME, ['acme'])
        self.assertEqual(len(found), 1)
        self.assertNotIn('acme', found[0].lower())


class Links(unittest.TestCase):
    def test_private_projects_never_link_to_code(self):
        p = build.links({'repo': 'x', 'private': True, 'workflow': 'ci.yml'})
        self.assertIsNone(p['code'])
        self.assertIsNone(p['run'])


if __name__ == '__main__':
    unittest.main()
