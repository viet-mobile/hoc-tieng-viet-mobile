# -*- coding: utf-8 -*-
"""Adds the compound words found by scripts/glossary_candidates.py to the glossary.

  1. scripts/data/glossary_candidates.json  ->  entries of vietnamese_terminology_dict.json (vi + Korean meaning)
  2. python scripts/build_multilingual_dict.py then fills the other 10 languages (cs, zh_cn, zh, en, fr, de, hu, id, ja, pl;
     standard order A~L as in GEMINI.md) for the new entries; existing entries are never changed.

Korean meanings come from the machine translation of the bare compound; CURATED below overrides the ones that need the
Jehovah's Witnesses wording or a dictionary form.

    python scripts/extend_glossary.py
    python scripts/build_multilingual_dict.py
"""
import importlib.util, json, os, re, sys, time, unicodedata
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TERM = os.path.join(ROOT, 'vietnamese_terminology_dict.json')
CAND = os.path.join(ROOT, 'scripts', 'data', 'glossary_candidates.json')

# function syllables: a two-syllable pair made only of these is a phrase, not a word to add
STOP = set('có một là không thì phải và của mà còn hay ai nào sao cho đến với như cũng chỉ để nếu khi này đó những các được đã sẽ rất cả nên '
           'trong ra vào lên xuống lại cứ vẫn bị do vì tuy nhưng hoặc thế vậy gì đâu bao nhiêu mọi từng ở tại theo về trên dưới sau trước hơn nhất quá lắm'.split())

CURATED = {
    'kinh hoàng': '소름 끼치는, 끔찍한; 공포',
    'điệp khúc': '후렴, 코러스',
    'tiếng việt': '베트남어',
    'thần khí': '영(靈), 하느님의 활동력',
    'tế lễ': '제물, 제사',
    'nghe nói': '듣자 하니, 소문에 듣다',
}


def load_builder():
    spec = importlib.util.spec_from_file_location('bmd', os.path.join(ROOT, 'scripts', 'build_multilingual_dict.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    b = load_builder()
    cand = json.load(open(CAND, encoding='utf-8'))
    term = json.load(open(TERM, encoding='utf-8'))
    have = {unicodedata.normalize('NFC', e['vi']).strip().lower() for e in term['entries']}
    words = []
    for w in cand:
        w = unicodedata.normalize('NFC', w).strip()
        parts = w.split()
        if w.lower() in have or '-' in w:
            continue
        if len(parts) == 2 and all(p in STOP for p in parts):
            continue
        words.append(w)
    print('candidates:', len(cand), ' to add:', len(words))

    BATCH = 40
    batches = [words[i:i + BATCH] for i in range(0, len(words), BATCH)]

    def run(batch):
        out = b.translate_batch_gt(batch, 'ko')
        time.sleep(0.05)
        return out

    ko = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        for batch, res in zip(batches, ex.map(run, batches)):
            for w, k in zip(batch, res):
                ko[w] = k
    added = 0
    for w in words:
        meaning = CURATED.get(w) or ko.get(w, '')
        if not meaning or meaning.lower() == w.lower():
            continue
        term['entries'].append({'vi': w, 'ko': meaning, 'hanja': '', 'tags': ['corpus_compound'], 'sources': ['corpus_compound']})
        added += 1
    term['total_entries'] = len(term['entries'])
    term['version'] = '2.1.0'
    json.dump(term, open(TERM, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('entries added:', added, ' total:', term['total_entries'])


main()
