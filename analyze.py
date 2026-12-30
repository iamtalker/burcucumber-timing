"""data/observations.csv(한국)와 data/japan.csv(일본)의 판정을 세어 data/summary.json을 만든다."""
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent


def load():
    with open(HERE / 'data/observations.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def unique(rows, column):
    """같은 사람이 같은 날 올린 같은 판정은 하나로 센다."""
    seen, out = set(), []
    for r in rows:
        key = (r['날짜'], r['관찰자번호'], r[column], r['거리'] if column == '2차판정' else '')
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def tenday(date):
    month, day = int(date[5:7]), int(date[8:])
    return f"{month}월 {'초순 중순 하순'.split()[min((day - 1) // 10, 2)]}"


def summarize(rows):
    first = unique([r for r in rows if r['1차판정'] != '제외'], '1차판정')
    table = {}
    for r in sorted(first, key=lambda r: r['날짜'][5:]):
        table.setdefault(tenday(r['날짜']), Counter())[r['1차판정']] += 1

    near = unique([r for r in rows if r['거리'] == '가까움'], '2차판정')

    def window(start, end):
        part = [r for r in near if start <= r['날짜'][5:] <= end]
        flower = [r for r in part if r['2차판정'] != '안 보임']
        return {'꽃': len(flower), '전체': len(part),
                '관찰자': len({r['관찰자번호'] for r in part})}

    twice = [r for r in rows if r['2차판정']]
    fruit = [r for r in rows if r['1차판정'] in ('풋열매', '마른 열매')]
    return {
        '사진 관찰': len(rows), '센 관찰': len(first),
        '관찰자': len({r['관찰자번호'] for r in rows}),
        '열흘별': {k: dict(v) for k, v in table.items()},
        '가까운 사진': {'7월 11일~8월 20일': window('07-11', '08-20'),
                   '8월 21~31일': window('08-21', '08-31'),
                   '9월 1~20일': window('09-01', '09-20')},
        '두 판정 일치': [sum(r['1차판정'] == r['2차판정'] for r in twice), len(twice)],
        '9월 이후 첫 열매': min(r['날짜'][5:] for r in fruit),
        '첫 열매 이전 9월의 꽃': sum(r['1차판정'] == '꽃' and '09-01' <= r['날짜'][5:] < min(x['날짜'][5:] for x in fruit) for r in first),
    }


def load_japan():
    with open(HERE / 'data/japan.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def summarize_japan(rows):
    """한국과 위도가 비슷한 북위 33~39도의 가까운 사진만 센다. 한 사람의 하루는 뽑을 때 이미 한 건으로 줄였다."""
    near = [r for r in rows if r['거리'] == '가까움' and 33 <= float(r['위도']) <= 39]

    def window(start, end):
        part = [r for r in near if start <= r['날짜'][5:] <= end]
        return {'꽃': sum(r['판정'] in ('꽃', '열매') for r in part),
                '봉오리': sum(r['판정'] == '꽃봉오리' for r in part),
                '전체': len(part), '관찰자': len({r['관찰자번호'] for r in part})}

    return {
        '본 관찰': len(rows), '가까운 사진': len(near),
        '기간': {'7월 11일~8월 20일': window('07-11', '08-20'),
               '8월 21~31일': window('08-21', '08-31'),
               '9월 1~10일': window('09-01', '09-10'),
               '9월 11~20일': window('09-11', '09-20'),
               '9월 21~30일': window('09-21', '09-30')},
        '첫 열매': min((r['날짜'][5:] for r in near if r['판정'] == '열매'), default=None),
    }


if __name__ == '__main__':
    s = {**summarize(load()), '일본': summarize_japan(load_japan())}
    (HERE / 'data/summary.json').write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(s, ensure_ascii=False, indent=1))
