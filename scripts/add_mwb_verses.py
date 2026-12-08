"""Adds the Vietnamese WOL abbreviations used in the Life and Ministry Workbook details (Êxê, 1Cô, 1Ti ...) to the scripture
aliases of bible_cited_verses.json, then extracts every verse the MWB details cite (scripts/_mwb_missing_verses.json,
written by scripts/audit_mwb_scriptures.js) from the NWT epubs of all 12 languages (order A~L as in GEMINI.md).

    python scripts/add_mwb_verses.py aliases     # step 1
    node scripts/audit_mwb_scriptures.js          # step 2 (lists the verses still missing)
    python scripts/add_mwb_verses.py verses      # step 3
"""
import json, os, re, sys, zipfile, html

PATH = 'bible_cited_verses.json'
NEW_ALIASES = {
    '1cô': 46, '2cô': 47, '1ti': 54, '2sử': 14, 'ch': 20, 'gia': 59, 'phu': 5, 'rô': 45, 'th': 19, 'tr': 21,
    'ês': 23, 'êxê': 26, '1gi': 62,
}
LANG_CONFIGS = [('vi', 'VT'), ('cs', 'B'), ('zh_cn', 'CHS'), ('zh', 'CH'), ('en', 'E'), ('fr', 'F'), ('de', 'X'),
                ('hu', 'H'), ('id', 'IN'), ('ja', 'J'), ('ko', 'KO'), ('pl', 'P')]


class EpubExtractor:
    def __init__(self, epub_path):
        self.z = zipfile.ZipFile(epub_path, 'r')
        self.namelist = set(self.z.namelist())
        self.chapter_files = {}
        for b in range(1, 67):
            nav = f'OEBPS/biblechapternav{b}.xhtml'
            if nav in self.namelist:
                content = self.z.read(nav).decode('utf-8')
                for href, ch in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(\d+)</a>', content):
                    self.chapter_files[(b, int(ch))] = 'OEBPS/' + href.split('#')[0]

    @staticmethod
    def clean_text(raw, verse):
        s = raw
        s = re.sub(r'<a class=["\']xrefLink[^>]*>.*?</a>', '', s)
        s = re.sub(r'<a[^>]+epub:type=["\']noteref["\'][^>]*>.*?</a>', '', s)
        s = re.sub(r'<sup[^>]*>.*?</sup>', '', s)
        s = re.sub(r'<span class=["\']style-[a-z]["\']>[^<]*\[<em>[^<]*</em>\]</span>', '', s)
        s = re.sub(r'<p[^>]*class=["\'][^"\']*ss[^"\']*["\']>[^<]*</p>', '', s)
        s = re.sub(r'[\u0590-\u05FF]\s*\[[^\]]+\]', '', s)
        s = re.sub(r'<rt>.*?</rt>', '', s)
        s = re.sub(r'<rp>.*?</rp>', '', s)
        s = re.sub(r'</?(?:p|div|br|h\d|li|ul|ol)[^>]*>', ' ', s)
        s = re.sub(r'<[^>]+>', '', s)
        s = re.sub(r'<\s*span\s*$', '', s)
        s = html.unescape(s)
        s = re.sub(r'[\*\+]', '', s)
        s = re.sub(r'\s+', ' ', s).strip()
        s = re.sub(rf'^[>»\s]*{verse}\s*', '', s).strip()
        s = re.sub(r'^[>»\s]+', '', s).strip()
        s = re.sub(r'[\u0590-\u05FF]\s*(?:\[[^\]]*\]|\([^\)]*\))?', '', s).strip()
        if ' ^ ' in s:
            s = re.split(r'\s+\^\s+', s)[0].strip()
        return re.sub(r'\s+', ' ', s).strip()

    def chapter_verses(self, book, chapter):
        f = self.chapter_files.get((book, chapter))
        if not f or f not in self.namelist:
            return {}
        content = self.z.read(f).decode('utf-8')
        ms = list(re.finditer(rf'id=["\']chapter{chapter}_verse(\d+)["\']', content))
        out = {}
        for i, m in enumerate(ms):
            start = m.end()
            if i + 1 < len(ms):
                end = ms[i + 1].start()
            else:
                e = re.search(r'</div>\s*</div>|id=["\']bibleText["\']', content[start:])
                end = start + e.start() if e else start + 3000
            out[int(m.group(1))] = self.clean_text(content[start:end], int(m.group(1)))
        return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    data = json.load(open(PATH, encoding='utf-8'))
    if mode == 'aliases':
        data['aliases'].update(NEW_ALIASES)
        json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print('aliases added:', len(NEW_ALIASES))
    elif mode == 'verses':
        needed = json.load(open('scripts/_mwb_missing_verses.json'))
        by_ch = {}
        for b, c, v in needed:
            by_ch.setdefault((b, c), set()).add(v)
        added = 0
        for lang, code in LANG_CONFIGS:
            path = f'jw_extraction/bible_epubs/nwt_{code}.epub'
            if not os.path.exists(path):
                print('missing epub', path)
                continue
            ex = EpubExtractor(path)
            for (b, c), vs in by_ch.items():
                got = ex.chapter_verses(b, c)
                for v in vs:
                    key = f'{b}:{c}:{v}'
                    if v in got and got[v]:
                        data['verses'].setdefault(key, {})[lang] = got[v]
                        added += 1
                    else:
                        print('NOT FOUND', lang, key)
        json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print('verse texts added:', added, 'for', len(needed), 'verses')
    else:
        print(__doc__)


main()
