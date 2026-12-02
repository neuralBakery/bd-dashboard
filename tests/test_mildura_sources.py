import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bdintel.collector import Collector

class MilduraSourceTests(unittest.TestCase):
    def test_council_listing_discovers_article_and_reads_publication_date(self):
        cfg = json.loads(Path('config/sources.json').read_text())
        src = next(x for x in cfg['sources'] if x['name'] == 'Mildura Rural City Council')
        article = 'https://www.mildura.vic.gov.au/Latest-News/Test'
        listing = '<h1>Media Releases</h1><a href="/Latest-News/Test">Read</a><a href="/Contact-us/News-and-media/Public-Notices">Navigation</a>'
        body = '<h1>Grower support</h1><p class="published-on small-text">Published on 04 November 2026</p><p>Grower support body.</p>'
        with tempfile.TemporaryDirectory() as tmp:
            c = Collector(tmp, cfg)
            with patch.object(c, 'fetch', side_effect=[(listing, 'x', 'x'), (body,'y','y')]) as f:
                rows, errors, coverage = c.source(src)
        self.assertEqual(errors, [])
        self.assertEqual(coverage['discoveredLinks'],1)
        self.assertEqual(f.call_args.args,(article,))
        self.assertEqual(rows[0]['date'],'2026-11-04')
        self.assertEqual(rows[0]['paragraphs'], ['Grower support body.'])

    def test_shepparton_portal_reads_main_without_sidebar(self):
        url = 'https://shaping.greatershepparton.com.au/proposed-sale-land-stage-2-gv-link'
        html = ('<title>GV Link Enterprise Park</title><h1>Outside the project body'
                '<main><p>Proposed sale of industrial lots 5 and 6.</p></main>'
                '<aside><p>Unrelated sidebar.</p></aside>')
        with tempfile.TemporaryDirectory() as tmp:
            c = Collector(tmp, {})
            with patch.object(c, 'fetch', return_value=(html, 'x', 'x')):
                result = c.article(url)
        self.assertEqual(result['title'], 'GV Link Enterprise Park')
        self.assertEqual(result['paragraphs'], ['Proposed sale of industrial lots 5 and 6.'])
        self.assertIsNone(result['date'])
