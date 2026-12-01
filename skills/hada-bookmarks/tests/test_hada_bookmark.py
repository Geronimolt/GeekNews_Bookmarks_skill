import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'hada_bookmark.py'


def atom(*entries):
    return '<feed xmlns="http://www.w3.org/2005/Atom">' + ''.join(entries) + '</feed>'


def entry(topic_id, title):
    return f'''<entry><title>{title}</title><id>https://news.hada.io/topic?id={topic_id}</id>
    <link rel="alternate" href="https://news.hada.io/topic?id={topic_id}&amp;utm_source=feed"/>
    <updated>2026-12-02T00:00:00+09:00</updated><summary>요약 {title}</summary></entry>'''


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.old_data_dir = os.environ.get('HADA_BOOKMARKS_DATA_DIR')
        os.environ['HADA_BOOKMARKS_DATA_DIR'] = self.temp.name
        self.addCleanup(self.restore_data_dir)
        spec = importlib.util.spec_from_file_location('hada_bookmark', SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def restore_data_dir(self):
        if self.old_data_dir is None:
            os.environ.pop('HADA_BOOKMARKS_DATA_DIR', None)
        else:
            os.environ['HADA_BOOKMARKS_DATA_DIR'] = self.old_data_dir

    def test_paths_follow_hermes_data_dir(self):
        root = Path(self.temp.name)
        self.assertEqual(self.module.BOOKMARKS, root / 'hada-news-bookmarks.json')
        self.assertEqual(self.module.STATE, root / 'hada-news-state.json')

    def test_first_feed_run_seeds_without_alerting(self):
        result = self.module.process_feed(atom(entry('38199', '첫 글')))
        self.assertTrue(result['baseline'])
        self.assertEqual(result['new'], [])
        state = json.loads(self.module.STATE.read_text())
        self.assertEqual(state['seen'][0]['id'], '38199')

    def test_saved_bookmark_keeps_feed_summary(self):
        import contextlib
        import io
        self.module.process_feed(atom(entry('38199', '저장할 글')))
        with contextlib.redirect_stdout(io.StringIO()):
            self.module.bookmark('저장할 글', 'test-user')
            self.module.show_bookmark('1', as_json=True)
        saved = json.loads(self.module.BOOKMARKS.read_text())['bookmarks'][0]
        self.assertEqual(saved['summary'], '요약 저장할 글')

    def test_save_show_delete_round_trip(self):
        import contextlib
        import io
        self.module.process_feed(atom(entry('38199', 'CRUD 글')))
        with contextlib.redirect_stdout(io.StringIO()):
            self.module.bookmark('38199', 'test-user')
        shown_out = io.StringIO()
        with contextlib.redirect_stdout(shown_out):
            self.module.show_bookmark('38199', as_json=True)
        deleted_out = io.StringIO()
        with contextlib.redirect_stdout(deleted_out):
            self.module.delete_bookmark('38199', as_json=True)
        self.assertEqual(json.loads(shown_out.getvalue())['topicUrl'], 'https://news.hada.io/topic?id=38199')
        self.assertEqual(json.loads(deleted_out.getvalue())['id'], '38199')
        self.assertEqual(json.loads(self.module.BOOKMARKS.read_text())['bookmarks'], [])

    def test_new_feed_entry_is_reported_once_with_canonical_url(self):
        self.module.process_feed(atom(entry('38199', '기존 글')))
        result = self.module.process_feed(atom(entry('38200', '새 글'), entry('38199', '기존 글')))
        self.assertEqual(len(result['new']), 1)
        self.assertEqual(result['new'][0]['topicUrl'], 'https://news.hada.io/topic?id=38200')
        self.assertEqual(result['new'][0]['number'], 1)
        self.assertEqual(self.module.process_feed(atom(entry('38200', '새 글'), entry('38199', '기존 글')))['new'], [])


if __name__ == '__main__':
    unittest.main()
