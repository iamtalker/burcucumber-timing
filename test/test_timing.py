import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import analyze


class Timing(unittest.TestCase):
    def setUp(self):
        self.rows = analyze.load()
        self.s = analyze.summarize(self.rows)

    def test_summary_is_current(self):
        saved = json.loads((ROOT / 'data/summary.json').read_text(encoding='utf-8'))
        self.assertEqual(saved, json.loads(json.dumps(self.s)))

    def test_tenday_edges(self):
        self.assertEqual([analyze.tenday('2025-08-' + d) for d in ('10', '11', '20', '21', '31')],
                         ['8월 초순', '8월 중순', '8월 중순', '8월 하순', '8월 하순'])

    def test_no_fruit_before_first_fruit_date(self):
        early = [r for r in self.rows if '07-01' <= r['날짜'][5:] < self.s['9월 이후 첫 열매']]
        self.assertFalse([r for r in early if '열매' in r['1차판정']])

    def test_jump_holds_when_each_observer_counts_once(self):
        def share(start, end):
            seen = {}
            for r in self.rows:
                if r['거리'] == '가까움' and start <= r['날짜'][5:] <= end:
                    seen[r['관찰자번호']] = seen.get(r['관찰자번호'], False) or r['2차판정'] == '꽃'
            return sum(seen.values()) / len(seen)
        self.assertLess(share('07-11', '08-20'), 0.3)
        self.assertGreater(share('09-01', '09-20'), 0.8)

    def test_published_columns_only(self):
        self.assertEqual(list(self.rows[0]), ['관찰번호', '날짜', '위도', '관찰자번호', '1차판정', '2차판정', '거리'])
        self.assertEqual(len({r['관찰번호'] for r in self.rows}), len(self.rows))

    def test_page_and_readme_numbers(self):
        w = self.s['가까운 사진']
        for name in ('index.html', 'README.md'):
            text = (ROOT / name).read_text(encoding='utf-8')
            for v in w.values():
                self.assertIn(f"{v['전체']}건 중 {v['꽃']}건", text, name)
            self.assertIn('9월 25일', text)
            self.assertIn('Claude', text)


if __name__ == '__main__':
    unittest.main()
