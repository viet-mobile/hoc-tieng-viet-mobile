# -*- coding: utf-8 -*-
"""Finds Vietnamese compound words (2-4 syllables) that occur in the app's texts but are missing from the word glossary
(multilingual_terminology_dict.json + the Korean lyric / terminology lists), so the word-touch popup falls back to
syllable-by-syllable meanings that are wrong for the compound (kinh hoàng -> 경 + 황).

Compound detection: maximum matching (fewest words) against the Vietnamese word lists in scripts/data
(Viet74K.txt, words_undertheseanlp.txt). Output: scripts/data/glossary_candidates.json  {compound: frequency}.

    python scripts/glossary_candidates.py
"""
import json, os, re, unicodedata
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA = os.path.join(ROOT, 'scripts', 'data')
TONE_MOVE = {'oà': 'òa', 'oá': 'óa', 'oả': 'ỏa', 'oã': 'õa', 'oạ': 'ọa', 'oè': 'òe', 'oé': 'óe', 'oẻ': 'ỏe', 'oẽ': 'õe', 'oẹ': 'ọe',
             'uỳ': 'ùy', 'uý': 'úy', 'uỷ': 'ủy', 'uỹ': 'ũy', 'uỵ': 'ụy'}
TONE_RE = re.compile('[ou][àáảãạèéẻẽẹỳýỷỹỵ]')
VI_CHARS = re.compile('[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]', re.I)
NON_VI = re.compile('[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3]')
TOKEN = r"[^\W\d_]+(?:[-'’][^\W\d_]+)*"
RUN = re.compile(TOKEN + r'(?:[ \t]+' + TOKEN + ')*')
TOK = re.compile(TOKEN)


def key(s):
    s = unicodedata.normalize('NFC', str(s or '')).lower()
    s = TONE_RE.sub(lambda m: TONE_MOVE.get(m.group(0), m.group(0)), s)
    return re.sub(r'\s+', ' ', s).strip()


def load_lexicon():
    lex = set()
    for line in open(os.path.join(DATA, 'Viet74K.txt'), encoding='utf-8'):
        w = key(line)
        if w:
            lex.add(w)
    for line in open(os.path.join(DATA, 'words_undertheseanlp.txt'), encoding='utf-8'):
        try:
            w = key(json.loads(line)['text'])
        except Exception:
            continue
        if w:
            lex.add(w)
    return {w for w in lex if 2 <= len(w.split()) <= 4 and '-' not in w}


def known_keys():
    ks = set()
    md = json.load(open(os.path.join(ROOT, 'multilingual_terminology_dict.json'), encoding='utf-8'))
    ks.update(key(e['vi']) for e in md['entries'])
    for f in ('vietnamese_terminology_dict.json', 'lyric_meanings_ko.json', 'lyric_meanings_approved_ko.json', 'lyric_meanings_predicate_ko.json'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            ks.update(key(e['vi']) for e in json.load(open(p, encoding='utf-8'))['entries'])
    app = open(os.path.join(ROOT, 'app_logic.js'), encoding='utf-8').read()
    for name in ('LYRIC_WORD_MEANINGS', 'LYRIC_WORD_KO_MEANINGS'):
        m = re.search(r'var ' + name + r' = \{(.*?)\n\s*\};', app, re.S)
        if m:
            ks.update(key(k) for k in re.findall(r'"([^"]+)"\s*:', m.group(1)))
    return ks


def corpus_strings():
    """Every string of the built data bundle / songs that looks Vietnamese."""
    for f in ('data_block.jeonju.js', 'songs_data.js'):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        text = open(p, encoding='utf-8').read()
        for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', text):
            raw = m.group(1)
            if len(raw) < 6 or not VI_CHARS.search(raw):
                continue
            try:
                s = json.loads('"' + raw + '"')
            except Exception:
                continue
            if not NON_VI.search(s):
                yield unicodedata.normalize('NFC', s)


def segment(tokens, lex, score=None):
    """Segmentation into words; returns the segments of >= 2 syllables (lower case, as written).
    score=None: fewest words (pass 1). With score(word) -> log probability: the most probable segmentation (pass 2)."""
    n = len(tokens)
    low = [t.lower() for t in tokens]
    NEG = -1e18
    best = [NEG] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0.0
    for i in range(n):
        if best[i] == NEG:
            continue
        for L in (1, 2, 3, 4):
            if i + L > n:
                break
            w = ' '.join(low[i:i + L])
            if L > 1 and w not in lex and key(w) not in lex:
                continue
            gain = -1.0 + 0.001 * L if score is None else score(w)
            val = best[i] + gain
            if val > best[i + L]:
                best[i + L], back[i + L] = val, i
    out, j = [], n
    while j > 0:
        i = back[j]
        if j - i >= 2:
            out.append(' '.join(low[i:j]))
        j = i
    return out


def main():
    import math
    lex = load_lexicon()
    known = known_keys()
    print('lexicon compounds:', len(lex), ' known glossary keys:', len(known))
    strings = list(corpus_strings())
    runs = []
    uni = Counter()
    for s in strings:
        for run in RUN.findall(s):
            toks = TOK.findall(run)
            for t in toks:
                uni[t.lower()] += 1
            if len(toks) >= 2:
                runs.append(toks)
    print('strings:', len(strings), ' runs:', len(runs))
    c1 = Counter()
    for toks in runs:
        for w in segment(toks, lex):
            c1[w] += 1
    total = float(sum(uni.values()))

    def score(w):
        if ' ' in w:
            return math.log((c1.get(w, 0) + 0.5) / total) + 0.3        # a listed compound needs real evidence to beat its syllables
        return math.log((uni.get(w, 0) + 0.5) / total)

    freq = Counter()
    for toks in runs:
        for w in segment(toks, lex, score):
            freq[w] += 1
    print('compounds found (pass 1 / pass 2):', len(c1), len(freq))
    missing = {}
    for w, c in freq.items():
        if key(w) not in known:
            missing[w] = missing.get(w, 0) + c
    print('missing from glossary:', len(missing))
    json.dump(dict(sorted(missing.items(), key=lambda kv: (-kv[1], kv[0]))), open(os.path.join(DATA, 'glossary_candidates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(sorted(missing.items(), key=lambda kv: -kv[1])[:60])
    print('kinh hoàng:', missing.get('kinh hoàng'), ' nên nỗi:', missing.get('nên nỗi'))
    print(Counter(min(c, 5) for c in missing.values()))


main()
