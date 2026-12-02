from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from check_source import HEADERS,extract,verify


class SourceTests(unittest.TestCase):
    def test_new_outcome_requires_review(self):
        header=''.join('<th>'+h+'</th>' for h in HEADERS)
        fixture=f'<table class="wb-tables"><tr>{header}</tr><tr><td>2025-05-01</td><td>Service</td><td><a href="https://www.canada.ca/">Seller</a></td><td>Pricing</td><td>Filed</td><td>keywords</td></tr></table>'
        approved=extract(fixture)
        verify(extract(fixture.replace('keywords','new tags')),approved)
        with self.assertRaisesRegex(ValueError,'Editorial review'):
            verify(extract(fixture.replace('Filed','Ruling issued')),approved)

    def test_unexpected_columns_fail(self):
        with self.assertRaisesRegex(ValueError,'columns'):
            extract('<html>Unavailable</html>')
