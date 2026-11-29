# -*- coding: utf-8 -*-
"""
Builds the complete internal Vietnamese multilingual dictionary covering all 12 standard languages:
- A: 베트남어 (vi)
- B: 체코어 (cs)
- C: 중국어(간체) (zh_cn)
- D: 중국어(번체) (zh)
- E: 영어 (en)
- F: 프랑스어 (fr)
- G: 독일어 (de)
- H: 헝가리어 (hu)
- I: 인도네시아어 (id)
- J: 일본어 (ja)
- K: 한국어 (ko)
- L: 폴란드어 (pl)

Combines curated translations from UNIFIED_WORDS, WATCHTOWER_VOCAB, WT_TRANSLATIONS,
vocab_chain, vocab_groups, vocab_theo, freq_vocab, word_meanings_extended,
and translates missing entries in batches with caching.
"""

import os
import sys
import json
import re
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

ALL_LANGS = ["vi", "cs", "zh_cn", "zh", "en", "fr", "de", "hu", "id", "ja", "ko", "pl"]

GT_LANG_MAP = {
    "cs": "cs",
    "zh_cn": "zh-CN",
    "zh": "zh-TW",
    "en": "en",
    "fr": "fr",
    "de": "de",
    "hu": "hu",
    "id": "id",
    "ja": "ja",
    "pl": "pl"
}

def translate_batch_gt(texts, target_lang, max_retries=3):
    """Translate a list of texts using Google Translate batch endpoint."""
    if not texts:
        return []
    gt_tl = GT_LANG_MAP.get(target_lang, target_lang)
    query = "\n".join(texts)
    url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=vi&tl={gt_tl}&dt=t&q=" + urllib.parse.quote(query)
    
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                combined = "".join(chunk[0] for chunk in data[0] if chunk and chunk[0])
                lines = combined.split("\n")
                if len(lines) == len(texts):
                    return [l.strip() for l in lines]
                elif len(lines) > len(texts):
                    return [lines[i].strip() for i in range(len(texts))]
                else:
                    # Line count mismatch, pad or fallback
                    results = [l.strip() for l in lines]
                    while len(results) < len(texts):
                        results.append("")
                    return results
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Warning: batch translation failed for {target_lang} (attempt {attempt+1}): {e}")
                # Fallback to individual translation
                fallback_results = []
                for t in texts:
                    try:
                        single_url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=vi&tl={gt_tl}&dt=t&q=" + urllib.parse.quote(t)
                        sreq = urllib.request.Request(single_url, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(sreq, timeout=8) as sresp:
                            sdata = json.loads(sresp.read().decode("utf-8"))
                            sres = "".join(chunk[0] for chunk in sdata[0] if chunk and chunk[0]).strip()
                            fallback_results.append(sres)
                    except Exception as se:
                        fallback_results.append("")
                    time.sleep(0.05)
                return fallback_results
            time.sleep(0.5 * (attempt + 1))
    return ["" for _ in texts]

def clean_key(s):
    if not s:
        return ""
    s = str(s).strip()
    s = re.sub(r"\(.*?\)", "", s)
    s = s.replace("/", " ")
    return re.sub(r"\s+", " ", s).strip().lower()

def main():
    print("Building internal multilingual dictionary...")
    cache_path = os.path.join(ROOT, "multilingual_terminology_dict.json")
    existing_cache = {}
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached_data = json.load(f)
                if isinstance(cached_data, dict) and "entries" in cached_data:
                    for item in cached_data["entries"]:
                        existing_cache[item["vi"].strip().lower()] = item
            print(f"Loaded {len(existing_cache)} cached entries from {cache_path}")
        except Exception as e:
            print(f"Warning reading cache: {e}")

    # 1. Load curated datasets
    curated_map = {}

    # Load UNIFIED_WORDS from data_block.js
    data_block_path = os.path.join(ROOT, "data_block.js")
    if os.path.exists(data_block_path):
        with open(data_block_path, "r", encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"const UNIFIED_WORDS = (\[.*?\]);\nconst ", text, re.DOTALL)
        if m:
            unified = json.loads(m.group(1))
            for w in unified:
                if "vi" not in w: continue
                k = w["vi"].strip().lower()
                m_val = w.get("kr") or w.get("meanings") or {}
                if isinstance(m_val, dict):
                    curated_map[k] = {lang: m_val.get(lang, "") for lang in ALL_LANGS}
                    curated_map[k]["vi"] = w["vi"]
                elif isinstance(m_val, str):
                    curated_map[k] = {"vi": w["vi"], "ko": m_val}

    # Load WATCHTOWER_VOCAB
    try:
        import watchtower_vocab_data
        for wk in watchtower_vocab_data.WATCHTOWER_VOCAB:
            for w in wk["words"]:
                k = w["vi"].strip().lower()
                curated_map.setdefault(k, {"vi": w["vi"]})
                mean = w.get("mean", {})
                for l in ["en", "ja", "ko", "zh"]:
                    if mean.get(l) and not curated_map[k].get(l):
                        curated_map[k][l] = mean[l]
    except Exception as e:
        print("WT vocab error:", e)

    # Load WT translations
    try:
        import watchtower_vocab_translations, watchtower_vocab_translations_fr_de_pl
        for k, v in watchtower_vocab_translations.WT_TRANSLATIONS.items():
            ck = k.strip().lower()
            curated_map.setdefault(ck, {"vi": k})
            curated_map[ck].update(v)
        for k, v in watchtower_vocab_translations_fr_de_pl.WT_TRANSLATIONS_FR_DE_PL.items():
            ck = k.strip().lower()
            curated_map.setdefault(ck, {"vi": k})
            curated_map[ck].update(v)
    except Exception as e:
        print("WT translations error:", e)

    # Load vocab lists
    for fname in ["vocab_chain.json", "vocab_groups.json", "vocab_theo.json", "freq_vocab.json"]:
        fpath = os.path.join(ROOT, fname)
        if not os.path.exists(fpath): continue
        with open(fpath, "r", encoding="utf-8") as f:
            d = json.load(f)
        if fname == "vocab_groups.json":
            for grp in d:
                for w in grp.get("words", []):
                    ck = w["word"].strip().lower()
                    curated_map.setdefault(ck, {"vi": w["word"]})
                    for l, val in w.get("meaning", {}).items():
                        if val and not curated_map[ck].get(l):
                            curated_map[ck][l] = val
        elif isinstance(d, list):
            for item in d:
                w_str = item.get("vi") or item.get("word")
                if not w_str: continue
                ck = w_str.strip().lower()
                curated_map.setdefault(ck, {"vi": w_str})
                m_obj = item.get("meaning") or item.get("kr") or {}
                if isinstance(m_obj, dict):
                    for l, val in m_obj.items():
                        if val and not curated_map[ck].get(l):
                            curated_map[ck][l] = val

    # Load term_dict
    term_dict_path = os.path.join(ROOT, "vietnamese_terminology_dict.json")
    with open(term_dict_path, "r", encoding="utf-8") as f:
        term_dict = json.load(f)["entries"]

    print(f"Total base entries in term_dict: {len(term_dict)}")

    all_entries = []
    seen_keys = set()

    for r in term_dict:
        vi = r["vi"]
        ck = vi.strip().lower()
        if ck in seen_keys:
            continue
        seen_keys.add(ck)

        entry = {
            "vi": vi,
            "cs": "",
            "zh_cn": "",
            "zh": "",
            "en": "",
            "fr": "",
            "de": "",
            "hu": "",
            "id": "",
            "ja": "",
            "ko": r["ko"],
            "pl": "",
            "hanja": r.get("hanja", "")
        }

        # Check existing cache
        if ck in existing_cache:
            for l in ALL_LANGS:
                if existing_cache[ck].get(l):
                    entry[l] = existing_cache[ck][l]

        # Check curated
        if ck in curated_map:
            for l in ALL_LANGS:
                if not entry.get(l) and curated_map[ck].get(l):
                    entry[l] = curated_map[ck][l]

        all_entries.append(entry)

    # Count missing per language
    target_langs = [l for l in ALL_LANGS if l not in ("vi", "ko")]
    print("Checking missing translations...")
    for l in target_langs:
        missing = [e for e in all_entries if not e.get(l)]
        print(f"  {l}: {len(missing)} missing")

    # Batch translation for missing languages using ThreadPoolExecutor across languages
    BATCH_SIZE = 50
    def process_lang(l):
        missing_entries = [e for e in all_entries if not e.get(l)]
        if not missing_entries:
            return l, 0
        print(f"Translating {len(missing_entries)} missing entries for {l}...")
        for i in range(0, len(missing_entries), BATCH_SIZE):
            batch = missing_entries[i:i + BATCH_SIZE]
            texts = [e["vi"] for e in batch]
            translations = translate_batch_gt(texts, l)
            for e, tr in zip(batch, translations):
                if tr:
                    e[l] = tr
            time.sleep(0.08)
        print(f"[{l}] Finished translation")
        return l, len(missing_entries)

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(process_lang, l) for l in target_langs]
        for f in as_completed(futures):
            res_l, count = f.result()
            print(f"  ==> Language {res_l} complete ({count} entries)")

    # Set vi definition if empty
    for e in all_entries:
        if not e.get("vi"):
            e["vi"] = e["vi"]

    # Format output dictionary preserving standard 12-language order:
    # A: vi, B: cs, C: zh_cn, D: zh, E: en, F: fr, G: de, H: hu, I: id, J: ja, K: ko, L: pl
    final_entries = []
    for e in all_entries:
        ordered_entry = {
            "vi": e["vi"],
            "cs": e.get("cs", ""),
            "zh_cn": e.get("zh_cn", ""),
            "zh": e.get("zh", ""),
            "en": e.get("en", ""),
            "fr": e.get("fr", ""),
            "de": e.get("de", ""),
            "hu": e.get("hu", ""),
            "id": e.get("id", ""),
            "ja": e.get("ja", ""),
            "ko": e.get("ko", ""),
            "pl": e.get("pl", ""),
            "hanja": e.get("hanja", "")
        }
        final_entries.append(ordered_entry)

    output_data = {
        "version": "1.0.0",
        "description": "Multilingual Vietnamese Word and Terminology Dictionary (12 Standard Languages: vi, cs, zh_cn, zh, en, fr, de, hu, id, ja, ko, pl)",
        "languages": ALL_LANGS,
        "total_entries": len(final_entries),
        "entries": final_entries
    }

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=1)

    print(f"Successfully generated {len(final_entries)} entries in {cache_path}")

if __name__ == "__main__":
    main()
