# -*- coding: utf-8 -*-
"""'để' is used far more often as "in order to" (~하기 위해) than as "push": makes the purpose sense the first meaning of the
word in every glossary source (freq_vocab.json [어휘] entry, word_meanings_extended.json sense, the Korean and the
12-language terminology dictionaries). Order A~L as in GEMINI.md. The popup shows the first ';' part of a [어휘] meaning."""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
M = {
    'ko': '~하기 위해; 두다, 놓다',
    'cs': 'aby, za účelem; položit, nechat',
    'zh_cn': '为了；放置',
    'zh': '為了；放置',
    'en': 'in order to; to put, to leave',
    'fr': 'pour, afin de; poser, laisser',
    'de': 'um … zu; stellen, legen, lassen',
    'hu': 'hogy, azért hogy; tesz, hagy',
    'id': 'untuk, supaya; menaruh, membiarkan',
    'ja': '〜するために；置く',
    'pl': 'aby, żeby; kłaść, zostawiać',
}


def rw(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def main():
    # 1. freq_vocab.json  ([어휘] / UNIFIED_WORDS source)
    p = os.path.join(ROOT, 'freq_vocab.json')
    t = rw(p)
    nl = '\r\n' if '\r\n' in t else '\n'
    old = nl.join(['  "kr": {', '   "ko": "밀다",', '   "zh": "推",', '   "en": "push",', '   "ja": "押す",',
                   '   "de": "stellen, legen, lassen",', '   "fr": "poser, mettre, laisser",', '   "pl": "kłaść, stawiać, zostawiać"',
                   '  },', '  "vi": "để"'])
    new = nl.join(['  "kr": {'] + ['   "%s": "%s"%s' % (k, M[k], ',' if k != 'pl' else '') for k in ('ko', 'zh', 'en', 'ja', 'de', 'fr', 'pl')] +
                  ['  },', '  "vi": "để"'])
    assert t.count(old) == 1, t.count(old)
    write(p, t.replace(old, new))

    # 2. word_meanings_extended.json  (cs / hu / id / zh_cn by the "vi|ko" sense key)
    p = os.path.join(ROOT, 'word_meanings_extended.json')
    t = rw(p)
    old = '"để|밀다": {"vi": "để", "ko": "밀다", "scope": "UNIFIED", "m": {"cs": ["položit, nechat", "AI_VI_KO_CROSSCHECK_CS", "vi+ko; cross-check en/zh/ja/de/fr/pl"], "hu": ["tesz, hagy", "AI_VI_KO_CROSSCHECK_HU", "vi+ko; cross-check en/zh/ja/de/fr/pl"], "id": ["menaruh, membiarkan", "AI_VI_KO_CROSSCHECK_ID", "vi+ko; cross-check en/zh/ja/de/fr/pl"], "zh_cn": ["推", "ZH_TRAD_TO_SIMP", "OpenCC 1.4.2 t2s from zh"]}}'
    basis = 'vi+ko; cross-check en/zh/ja/de/fr/pl'
    new = '"để|%s": {"vi": "để", "ko": "%s", "scope": "UNIFIED", "m": {"cs": ["%s", "AI_VI_KO_CROSSCHECK_CS", "%s"], "hu": ["%s", "AI_VI_KO_CROSSCHECK_HU", "%s"], "id": ["%s", "AI_VI_KO_CROSSCHECK_ID", "%s"], "zh_cn": ["%s", "ZH_TRAD_TO_SIMP", "OpenCC 1.4.2 t2s from zh"]}}' % (
        M['ko'], M['ko'], M['cs'], basis, M['hu'], basis, M['id'], basis, M['zh_cn'])
    assert t.count(old) == 1, t.count(old)
    write(p, t.replace(old, new))

    # 3. terminology dictionaries (word-touch popup for single words that are not in the [어휘] list; multi-language)
    p = os.path.join(ROOT, 'vietnamese_terminology_dict.json')
    d = json.loads(rw(p))
    n = 0
    for e in d['entries']:
        if e['vi'].strip().lower() == 'để':
            e['ko'] = M['ko']
            n += 1
    assert n == 1
    write(p, json.dumps(d, ensure_ascii=False, indent=1))

    p = os.path.join(ROOT, 'multilingual_terminology_dict.json')
    d = json.loads(rw(p))
    n = 0
    for e in d['entries']:
        if e['vi'].strip().lower() == 'để':
            for k, v in M.items():
                e[k] = v
            n += 1
    assert n == 1
    write(p, json.dumps(d, ensure_ascii=False, indent=1))
    print('updated 4 sources')


main()
