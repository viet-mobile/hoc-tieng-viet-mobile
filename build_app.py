import argparse
import json
import os
import re
from site_profiles import (JW_ONLY_CONSTS, STRUCTURED_EMPTY_SHAPES, RELIGIOUS_FILTER_TERMS,
                            GENERAL_CONSTS_NEEDING_ENTRY_FILTER)
from pronunciation_data import (TONES, ALPHABET, ALPHABET_NOTE, CONSONANTS_SIMPLE,
                                 CONSONANTS_COMPLEX, VOWELS_SIMPLE, VOWELS_COMPLEX,
                                 NORTH_SOUTH_DIFFS, NORTH_SOUTH_NOTE, NORTH_SOUTH_EXTRA_NOTES, HANOI_CHART, SAIGON_CHART, TELEX_GUIDE, HANOI_EXAMPLES)
from rhyme_data import RHYME_GROUPS, TONE_ZH_CORR
from bible_numbers_data import (BIBLE_BOOKS_OT, BIBLE_BOOKS_NT, NUMBERS_BASIC, NUMBERS_TEEN,
                                 NUMBERS_TENS, NUMBERS_TENS_NOTE, NUMBERS_HUNDREDS,
                                 NUMBERS_LARGE, NUMBERS_SPECIAL, NUMBER_FORMAT_NOTE,
                                 NUMBER_DECIMAL_EXAMPLE)
from tone_pairs_data import TONE_PAIRS
from grammar_data import GRAMMAR_INTRO, GRAMMAR_UNITS, GRAMMAR_A1_A2_PATTERNS
from grammar_a1a2_ai_translations import apply_a1a2_ai_translations
GRAMMAR_A1_A2_PATTERNS = apply_a1a2_ai_translations(GRAMMAR_A1_A2_PATTERNS)  # adds meaning/tr; source fields untouched
from grammar_lessons_ai_translations import apply_grammar_lessons_ai_translations
GRAMMAR_INTRO = apply_grammar_lessons_ai_translations(GRAMMAR_INTRO)  # fills cs/zh_cn/hu/id only where missing
GRAMMAR_UNITS = apply_grammar_lessons_ai_translations(GRAMMAR_UNITS)
from user_words_data import USER_NEW_WORDS
from unified_words_builder import gather_learning_corpus, build_unified_words, add_source_words
from word_meanings_extended import apply_extended_meanings, with_extended_meanings
from sentence_builder_data import (SB_PRONOUNS, SB_NOUN_SUBJECTS, SB_INTRANS_VERBS, SB_TRANS_VERBS,
                                    SB_AUX_VERBS, SB_OBJECT_NOUNS, SB_ADJECTIVES, SB_CONNECTIVES,
                                    SB_TIME_ADV, SB_PLACE_ADV, SB_MANNER_ADV, SB_SENTENCE_TYPES, SB_WH_WORDS,
                                    SB_COMPLEMENT_NOUNS, SB_PREPOSITIONS)
from curriculum_data import WELCOME_TEXT, COURSE_PHASES, WEEK16_TOC
from culture_data import CULTURE_ARTICLES
from culture_ai_translations import apply_culture_ai_translations
CULTURE_ARTICLES = apply_culture_ai_translations(CULTURE_ARTICLES)  # adds *Tr objects; source fields untouched
from offer_talks_data import OFFER_TALKS, KINGDOM_SONGS, PRAYER_TEMPLATE
from neighbor_conversations_data import NEIGHBOR_CONVERSATIONS
from daily_conversations_data import DAILY_CONVERSATIONS
from daily_conversations_i18n import apply_daily_ai_translations
# Source keeps vi/ko/zh/en/ja; cs/zh_cn/fr/de/hu/id/pl come from the separate AI-translation layer
# (each conversation is tagged with the languages it received in `aiLangs`).
DAILY_CONVERSATIONS = apply_daily_ai_translations(DAILY_CONVERSATIONS)

def normalize_korean_text(s):
    if not s or not isinstance(s, str):
        return s
    import re
    s = re.sub(r'나\s*\(\s*형\s*/\s*오빠\s*\)', '형', s)
    s = re.sub(r'나\s*\(\s*오빠\s*/\s*형\s*\)', '형', s)
    s = re.sub(r'나\s*\(\s*누나\s*/\s*언니\s*\)', '언니', s)
    s = re.sub(r'나\s*\(\s*언니\s*/\s*누나\s*\)', '언니', s)
    s = re.sub(r'나\s*\(\s*형\s*\)', '형', s)
    s = re.sub(r'나\s*\(\s*오빠\s*\)', '오빠', s)
    s = re.sub(r'나\s*\(\s*누나\s*\)', '누나', s)
    s = re.sub(r'나\s*\(\s*언니\s*\)', '언니', s)

    s = re.sub(r'저\s*\(\s*동생\s*\)', '저', s)
    s = re.sub(r'너\s*\(\s*동생\s*\)', '너', s)

    s = re.sub(r'형은\s*/\s*오빠는', '형은', s)
    s = re.sub(r'오빠는\s*/\s*형은', '형은', s)
    s = re.sub(r'누나\s*/\s*언니의', '언니의', s)
    s = re.sub(r'누나의\s*/\s*언니의', '언니의', s)
    s = re.sub(r'언니의\s*/\s*누나의', '언니의', s)
    s = re.sub(r'언니\s*/\s*누나의', '언니의', s)

    s = re.sub(r'형([가-힣]*)\s*/\s*오빠([가-힣]*)', lambda m: '형' + (m.group(1) or m.group(2)), s)
    s = re.sub(r'오빠([가-힣]*)\s*/\s*형([가-힣]*)', lambda m: '형' + (m.group(2) or m.group(1)), s)
    s = re.sub(r'누나([가-힣]*)\s*/\s*언니([가-힣]*)', lambda m: '언니' + (m.group(2) or m.group(1)), s)
    s = re.sub(r'언니([가-힣]*)\s*/\s*누나([가-힣]*)', lambda m: '언니' + (m.group(1) or m.group(2)), s)

    s = re.sub(r'\s*\(\s*(?:동생|가지다\s*의미|의문문\s*요소|건강하게)\s*\)', '', s)

    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\s+([?.!,])', r'\1', s).strip()
    return s

for conv in DAILY_CONVERSATIONS:
    for turn in conv.get("turns", []):
        if "ko" in turn and isinstance(turn["ko"], str):
            turn["ko"] = normalize_korean_text(turn["ko"])

from general_pdf_ai_translations import GENERAL_PDF_SENTENCE_AI_TRANSLATIONS
from lff_data import LFF_CONVERSATIONS
from lpd_data import LPD_LESSONS
from bible_names_data import BIBLE_NAMES
from basic_words_list import BASIC_WORD_GROUPS
from antonym_data import ANTONYM_PAIRS
from sentence_gen_data import SENTENCE_GEN_INTRO, SENTENCE_GEN_BANK, SENTENCE_GEN_STAGES
from grammar_extra_data import CONNECTIVES, MOTION_VERBS, POSITION_PREPS, POSITION_EXAMPLES, DIRECTION_DIALOGUES
from grammar_dict_data import GRAMMAR_DICT, GRAMMAR_B1_B2_PATTERNS
from dialect_words_data import DIALECT_WORDS
from calendar_data import MONTHS, DAYS, SEASONS, DATES, DATE_ORDER_NOTE, DATE_MONG_NOTE, YEAR_LE_NOTE
from word_order_reversed_data import WORD_ORDER_REVERSED_EXTRA
from weekly_assignments_data import WEEKLY_ASSIGNMENTS
from time_data import TIME_ORDER_NOTE, TIME_RUOI_KEM_NOTE, TIME_PERIODS, TIME_HOURS, TIME_EXAMPLES
from vocab_study_plan_data import VOCAB_PLAN
from watchtower_vocab_data import WATCHTOWER_VOCAB
from watchtower_vocab_translations import apply_wt_translations
apply_wt_translations(WATCHTOWER_VOCAB)   # cs / hu / id / zh_cn meanings of the 823 study words new to [단어] (only where a language is still empty)
from watchtower_vocab_translations_fr_de_pl import apply_wt_translations_fr_de_pl
apply_wt_translations_fr_de_pl(WATCHTOWER_VOCAB)   # fr / de / pl meanings of the study words that had none (only where a language is still empty)
from usage_guide_data import USAGE_GUIDE_COMMON, USAGE_GUIDE_TABS
from course_materials import add_general_materials, remove_jw_event_items, grammar_plan
from course_i18n import complete_course_texts
from pronunciation_comparison import build_pron_comparison
from tts_guide_data import TTS_GUIDE, TTS_GUIDE_ORDER, home_screen_guide

app_data = json.load(open("app_data.json", encoding="utf-8"))
vocab_chain = json.load(open("vocab_chain.json", encoding="utf-8"))
vocab_groups = json.load(open("vocab_groups.json", encoding="utf-8"))
vocab_theo = json.load(open("vocab_theo.json", encoding="utf-8"))
freq_vocab = json.load(open("freq_vocab.json", encoding="utf-8"))
enjoy_life_forever_raw = json.load(open("enjoy_life_forever_data.json", encoding="utf-8"))

ELF_LANG_ORDER = ["vi", "cs", "zh_cn", "zh", "en", "fr", "de", "hu", "id", "ja", "ko", "pl"]

def build_enjoy_life_forever(raw):
    """Converts the raw Excel-derived {sheet, rows} list into the richer
    {id, sheet, type, lesson, part, labelKo, rowCount, rows} unit shape the
    LFF2 renderer in app_logic.js expects. type/lesson/part/labelKo are derived
    purely from each sheet's position/name -- the publication's own fixed
    Section 1-4 structure -- never hand-copied from a prior data file, so a
    revised Excel (different row counts, expanded language columns) converts
    correctly without any manual bookkeeping."""
    special_labels = {
        "Ready": "나는 준비가 되었는가?",
        "Endnotes": "참조 자료",
        "Start Read the Bible": "성경 읽기를 시작해 보세요",
        "Track Your Bible Reading": "성경을 얼마나 읽었는지 표시해 보세요",
    }

    def classify(sheet_id):
        if sheet_id.isdigit():
            return {"type": "lesson", "lesson": int(sheet_id), "labelKo": sheet_id + "과"}
        if len(sheet_id) >= 2 and sheet_id[0] == "R" and sheet_id[1:].isdigit():
            part = int(sheet_id[1:])
            return {"type": "review", "part": part, "labelKo": "제" + str(part) + "부 복습"}
        if len(sheet_id) >= 2 and sheet_id[0] == "M" and sheet_id[1:].isdigit():
            part = int(sheet_id[1:])
            return {"type": "media", "part": part, "labelKo": "제" + str(part) + "부 미디어 자료"}
        if sheet_id in special_labels:
            return {"type": "special", "labelKo": special_labels[sheet_id]}
        raise ValueError("unrecognized Enjoy Life Forever sheet id: " + repr(sheet_id))

    units = []
    for i, sheet in enumerate(raw["sheets"]):
        sheet_id = str(sheet["sheet"])
        meta = classify(sheet_id)
        unit = {"id": i + 1, "sheet": sheet_id, "type": meta["type"]}
        if "lesson" in meta:
            unit["lesson"] = meta["lesson"]
        if "part" in meta:
            unit["part"] = meta["part"]
        unit["labelKo"] = meta["labelKo"]
        unit["rowCount"] = len(sheet["rows"])
        unit["rows"] = [
            {"row": row["row"], **{lang: row.get(lang) or "" for lang in ELF_LANG_ORDER}}
            for row in sheet["rows"]
        ]
        units.append(unit)

    return {
        "schemaVersion": 1,
        "source": raw.get("source_excel", "Enjoy Life Forever(4).xlsx"),
        "target": "[문장] > [행복한 삶을 영원히]",
        "languageOrder": ELF_LANG_ORDER,
        "languages": {
            "vi": "Tiếng Việt", "ko": "한국어", "zh": "中文繁體", "en": "English", "ja": "日本語",
            "de": "Deutsch", "fr": "Français", "pl": "Polski", "cs": "Čeština", "hu": "Magyar",
            "zh_cn": "中文简体", "id": "Bahasa Indonesia",
            "vi": "Tiếng Việt", "cs": "Čeština", "zh_cn": "中文简体", "zh": "中文繁體", "en": "English",
            "fr": "Français", "de": "Deutsch", "hu": "Magyar", "id": "Bahasa Indonesia", "ja": "日本語",
            "ko": "한국어", "pl": "Polski",
        },
        "unitCount": len(units),
        "alignmentRule": "Excel의 동일 행을 12개 언어의 대응 행으로 그대로 보존합니다. 번역/재작성/외부 자료 추가 없음.",
        "units": units,
    }

enjoy_life_forever_data = build_enjoy_life_forever(enjoy_life_forever_raw)

love_people_raw = json.load(open("love_people_data.json", encoding="utf-8"))
watchtower_study_raw = json.load(open("watchtower_study_data.json", encoding="utf-8"))

ELF_LANGUAGE_NAMES = {
    "vi": "Tiếng Việt", "ko": "한국어", "zh": "中文繁體", "en": "English", "ja": "日本語",
    "de": "Deutsch", "fr": "Français", "pl": "Polski", "cs": "Čeština", "hu": "Magyar",
    "zh_cn": "中文简体", "id": "Bahasa Indonesia",
    "vi": "Tiếng Việt", "cs": "Čeština", "zh_cn": "中文简体", "zh": "中文繁體", "en": "English",
    "fr": "Français", "de": "Deutsch", "hu": "Magyar", "id": "Bahasa Indonesia", "ja": "日本語",
    "ko": "한국어", "pl": "Polski",
}

def build_love_people_full(raw):
    """Full row-by-row transcription of Love people(3).xlsx (15 sheets: lessons 1-12 +
    appendices A-C), independent of the hand-curated LPD_LESSONS excerpts already used by
    [사람들을 사랑하고 제자로] -- that curated selection is untouched; this is a separate,
    complete-original-text view, mirroring how ENJOY_LIFE_FOREVER coexists with LFF_CONVERSATIONS."""
    appendix_labels = {"Appendix A": "부록 가", "Appendix B": "부록 나", "Appendix C": "부록 다"}
    units = []
    for i, sheet in enumerate(raw["sheets"]):
        sheet_id = str(sheet["sheet"])
        if sheet_id.isdigit():
            unit = {"id": i + 1, "sheet": sheet_id, "type": "lesson", "lesson": int(sheet_id), "labelKo": sheet_id + "과"}
        elif sheet_id in appendix_labels:
            unit = {"id": i + 1, "sheet": sheet_id, "type": "special", "labelKo": appendix_labels[sheet_id]}
        else:
            raise ValueError("unrecognized Love People sheet id: " + repr(sheet_id))
        unit["rowCount"] = len(sheet["rows"])
        unit["rows"] = [
            {"row": row["row"], **{lang: row.get(lang) or "" for lang in ELF_LANG_ORDER}}
            for row in sheet["rows"]
        ]
        units.append(unit)
    return {
        "schemaVersion": 1,
        "source": raw.get("source_excel", "Love people(3).xlsx"),
        "target": "[문장] > [사람들을 사랑하고 제자로(전체)]",
        "languageOrder": ELF_LANG_ORDER,
        "languages": ELF_LANGUAGE_NAMES,
        "unitCount": len(units),
        "alignmentRule": "Excel의 동일 행을 12개 언어의 대응 행으로 그대로 보존합니다. 번역/재작성/외부 자료 추가 없음.",
        "units": units,
    }

def build_watchtower_full(raw):
    """Full row-by-row transcription of Watchtower Study(3).xlsx (24 weekly sheets). Sheets
    with zero rows are future weeks the corrected Excel has not filled in yet -- per the rule
    that new-Excel blank cells/sheets are not errors to paper over, they are simply skipped
    rather than rendered as empty or backfilled from any other source."""
    units = []
    for sheet in raw["sheets"]:
        if not sheet["rows"]:
            continue
        sheet_id = str(sheet["sheet"])
        unit = {
            "id": len(units) + 1,
            "sheet": sheet_id,
            "type": "week",
            "week": int(sheet_id) if sheet_id.isdigit() else None,
        }
        unit["rowCount"] = len(sheet["rows"])
        unit["rows"] = [
            {"row": row["row"], **{lang: row.get(lang) or "" for lang in ELF_LANG_ORDER}}
            for row in sheet["rows"]
        ]
        units.append(unit)
    return {
        "schemaVersion": 1,
        "source": raw.get("source_excel", "Watchtower Study(3).xlsx"),
        "target": "[문장] > [파수대(전체)]",
        "languageOrder": ELF_LANG_ORDER,
        "languages": ELF_LANGUAGE_NAMES,
        "unitCount": len(units),
        "skippedEmptySheets": raw["sheet_count"] - len(units),
        "alignmentRule": "Excel의 동일 행을 12개 언어의 대응 행으로 그대로 보존합니다. 번역/재작성/외부 자료 추가 없음.",
        "units": units,
    }

love_people_full_data = build_love_people_full(love_people_raw)
watchtower_full_data = build_watchtower_full(watchtower_study_raw)

def enrich_curated_datasets(lff, lpd, wt, elf_raw, lpd_raw, wt_raw):
    """Enriches curated publications (LFF_CONVERSATIONS, LPD_LESSONS, WATCHTOWER_VOCAB)
    with authoritative translations from the Excel raw sources (Enjoy Life Forever(4).xlsx,
    Love people(3).xlsx, Watchtower Study(3).xlsx) across all 11 target languages:
    cs, zh_cn, zh, en, fr, de, hu, id, ja, ko, pl.
    No translations are fabricated, AI-generated, or backfilled from unrelated sources.
    Only authentic cells from the authoritative publications are attached."""
    import re
    target_langs = ["cs", "zh_cn", "zh", "en", "fr", "de", "hu", "id", "ja", "ko", "pl"]

    def clean_key(s):
        if not s:
            return ""
        s = s.replace('\xa0', ' ').replace('®', '')
        s = re.sub(r'^\s*\(?\s*(?:[0-9]+|[a-zA-Z])\s*[\.\)]\s*', '', s)
        s = re.sub(r'^[•\-\–—\*\s\d\.\,\(\)]+\s*', '', s)
        s = re.sub(r'\b[a-zA-Z]\b', '', s)
        s = re.sub(r'[\s\.\?!,;:\"\'“”‘’\(\)\[\]\—\-\–]+', ' ', s)
        return s.strip().lower()

    # A curated line is usually ONE sentence, while an Excel row is a whole numbered paragraph
    # ("9 Unser interaktiver Bibelkurs ... (Lies Jakobus 5:11.)"). Copying a row's cell into a
    # curated line is only correct when the row IS that line; when the line is just part of a
    # longer row, only the matching sentence(s) may be taken -- and only when the row splits
    # into the same number of sentences in both languages, so the positions line up. Anything
    # else stays blank rather than attaching the whole paragraph.
    para_num_re = re.compile(r'^\s*\d{1,3}\s+(?=\S)')
    sentence_end_re = re.compile(r'(?<=[.!?…。！？])[”’"」』)]*\s+(?=\S)|(?<=[。！？])(?=\S)')

    def split_row_sentences(text):
        text = para_num_re.sub('', (text or '').replace('\xa0', ' ')).strip()
        return [part.strip() for part in sentence_end_re.split(text) if part and part.strip()]

    def row_translation(vi, row, lang):
        """row[lang] if the row is exactly `vi`; the aligned sentence(s) if `vi` is a run of
        whole sentences inside the row; otherwise None."""
        target = row.get(lang)
        if not target:
            return None
        ck = clean_key(vi)
        row_vi = row.get("vi") or ""
        if clean_key(row_vi) == ck or clean_key(para_num_re.sub('', row_vi)) == ck:
            return para_num_re.sub('', target).strip() if para_num_re.match(row_vi) else target
        vi_parts = split_row_sentences(row_vi)
        tr_parts = split_row_sentences(target)
        if len(vi_parts) < 2 or len(vi_parts) != len(tr_parts):
            return None
        keys = [clean_key(part) for part in vi_parts]
        for i in range(len(keys)):
            for j in range(i, len(keys)):
                if " ".join(k for k in keys[i:j + 1] if k) == ck:
                    return " ".join(tr_parts[i:j + 1])
        return None

    def find_rows(vi, sheet_map, global_map):
        """Candidate rows for `vi`: exact matches first (sheet, then whole book), then rows
        that contain it (a longer paragraph). Rows SHORTER than `vi` are never used."""
        ck = clean_key(vi)
        raw_k = re.sub(r'\s+', ' ', (vi or '').replace('\xa0', ' ')).strip().lower()
        rows = []
        for m in (sheet_map, global_map):
            for key in (raw_k, ck):
                if key and m.get(key) is not None:
                    rows.append(m[key])
        if len(ck) > 10:
            for m in (sheet_map, global_map):
                for k, r in m.items():
                    if len(k) > len(ck) and ck in k:
                        rows.append(r)
        return rows

    def fill_from_rows(field, vi, rows):
        for lang in target_langs:
            if field.get(lang):
                continue
            for r in rows:
                tr = row_translation(vi, r, lang)
                if tr:
                    field[lang] = tr
                    break

    # 1. Enjoy Life Forever -> LFF_CONVERSATIONS
    elf_by_sheet = {}
    elf_global = {}
    for s in elf_raw.get("sheets", []):
        sid = str(s.get("sheet", "")).strip()
        elf_by_sheet[sid] = s.get("rows", [])
        for r in s.get("rows", []):
            vi = r.get("vi") or ""
            ck = clean_key(vi)
            raw_k = re.sub(r'\s+', ' ', vi.replace('\xa0', ' ')).strip().lower()
            if ck and ck not in elf_global:
                elf_global[ck] = r
            if raw_k and raw_k not in elf_global:
                elf_global[raw_k] = r

    for conv in lff:
        sheet_num = str(conv.get("num", "") or "").strip()
        if conv.get("kind") == "review" and conv.get("part"):
            sheet_num = "R" + str(conv.get("part"))
        elif conv.get("kind") == "ready":
            sheet_num = "Ready"
        sheet_rows = elf_by_sheet.get(sheet_num, [])
        sm = {}
        for r in sheet_rows:
            vi = r.get("vi") or ""
            ck = clean_key(vi)
            raw_k = re.sub(r'\s+', ' ', vi.replace('\xa0', ' ')).strip().lower()
            if ck:
                sm[ck] = r
            if raw_k:
                sm[raw_k] = r

        # Title
        if "title" in conv and isinstance(conv["title"], dict):
            t_vi = clean_key(conv["title"].get("vi", ""))
            for r in sheet_rows[:6]:
                if clean_key(r.get("vi", "")) == t_vi:
                    for lang in target_langs:
                        if (lang not in conv["title"] or not conv["title"][lang]) and r.get(lang):
                            conv["title"][lang] = r[lang]
                    break

        # Lines
        for line in conv.get("lines", []):
            vi = line.get("vi") or ""
            if vi:
                fill_from_rows(line, vi, find_rows(vi, sm, elf_global))

    # 2. Love People -> LPD_LESSONS
    lpd_by_sheet = {}
    lpd_global = {}
    for s in lpd_raw.get("sheets", []):
        sid = str(s.get("sheet", "")).strip()
        lpd_by_sheet[sid] = s.get("rows", [])
        for r in s.get("rows", []):
            vi = r.get("vi") or ""
            ck = clean_key(vi)
            raw_k = re.sub(r'\s+', ' ', vi.replace('\xa0', ' ')).strip().lower()
            if ck and ck not in lpd_global:
                lpd_global[ck] = r
            if raw_k and raw_k not in lpd_global:
                lpd_global[raw_k] = r

    for conv in lpd:
        sheet_num = str(conv.get("num", "") or "").strip()
        if conv.get("kind") == "appendix":
            sheet_num = "Appendix " + sheet_num
        sheet_rows = lpd_by_sheet.get(sheet_num, [])
        sm = {}
        for r in sheet_rows:
            vi = r.get("vi") or ""
            ck = clean_key(vi)
            raw_k = re.sub(r'\s+', ' ', vi.replace('\xa0', ' ')).strip().lower()
            if ck:
                sm[ck] = r
            if raw_k:
                sm[raw_k] = r

        # Title
        if "title" in conv and isinstance(conv["title"], dict):
            t_vi = clean_key(conv["title"].get("vi", ""))
            for r in sheet_rows[:6]:
                if clean_key(r.get("vi", "")) == t_vi:
                    for lang in target_langs:
                        if (lang not in conv["title"] or not conv["title"][lang]) and r.get(lang):
                            conv["title"][lang] = r[lang]
                    break

        # Lines
        for line in conv.get("lines", []):
            vi = line.get("vi") or ""
            if vi:
                fill_from_rows(line, vi, find_rows(vi, sm, lpd_global))

    # 3. Watchtower Study -> WATCHTOWER_VOCAB
    wt_global = {}
    wt_by_week = {}
    for s in wt_raw.get("sheets", []):
        sid = str(s.get("sheet", "")).strip()
        wt_by_week[sid] = s.get("rows", [])
        for r in s.get("rows", []):
            vi = r.get("vi") or ""
            ck = clean_key(vi)
            raw_k = re.sub(r'\s+', ' ', vi.replace('\xa0', ' ')).strip().lower()
            if ck and ck not in wt_global:
                wt_global[ck] = r
            if raw_k and raw_k not in wt_global:
                wt_global[raw_k] = r

    for wk in wt:
        week_num = str(wk.get("week", "") or "").strip()
        sheet_rows = wt_by_week.get(week_num, [])

        # Date range
        if "date_range" in wk and isinstance(wk["date_range"], dict) and sheet_rows:
            r0 = sheet_rows[0]
            for lang in target_langs:
                if (lang not in wk["date_range"] or not wk["date_range"][lang]) and r0.get(lang):
                    wk["date_range"][lang] = r0[lang]

        # Date range languages the source sheet does not give yet (watchtower_article_titles.py); never overrides it.
        from watchtower_article_titles import WT_DATE_RANGES_EXTRA
        if week_num.isdigit() and isinstance(wk.get("date_range"), dict):
            for lang, text in WT_DATE_RANGES_EXTRA.get(int(week_num), {}).items():
                if not wk["date_range"].get(lang):
                    wk["date_range"][lang] = text

        # Article title: each weekly sheet opens with the date line, the "BÀI HÁT <n> ..." song
        # line, then the article title -- only attached when that layout is actually present.
        if len(sheet_rows) >= 3 and (sheet_rows[1].get("vi") or "").startswith("BÀI HÁT"):
            title_row = sheet_rows[2]
            wk["article_title"] = {lang: title_row[lang] for lang in ["vi"] + target_langs if title_row.get(lang)}
        # Weeks the source sheet has no title row for yet: the titles from jw.org (watchtower_article_titles.py).
        if not wk.get("article_title"):
            from watchtower_article_titles import WT_ARTICLE_TITLES_EXTRA
            extra = WT_ARTICLE_TITLES_EXTRA.get(int(week_num)) if week_num.isdigit() else None
            if extra:
                wk["article_title"] = {lang: extra[lang] for lang in ["vi"] + target_langs if extra.get(lang)}

        # Word example sentences
        for word in wk.get("words", []):
            ex = word.get("example") or ""
            if ex:
                week_map = {}
                for r in sheet_rows:
                    rv = r.get("vi") or ""
                    for key in (clean_key(rv), re.sub(r'\s+', ' ', rv.replace('\xa0', ' ')).strip().lower()):
                        if key:
                            week_map.setdefault(key, r)
                rows = find_rows(ex, week_map, wt_global)
                if rows:
                    fill_from_rows(word.setdefault("example_mean", {}), ex, rows)

# Enrich curated publications with 12-language authoritative Excel translations
enrich_curated_datasets(
    LFF_CONVERSATIONS, LPD_LESSONS, WATCHTOWER_VOCAB,
    enjoy_life_forever_raw, love_people_raw, watchtower_study_raw
)

jw_extraction_data_path = os.path.join(os.path.dirname(__file__), "jw_extraction", "data", "derived_jw_data.json")
if os.path.exists(jw_extraction_data_path):
    with open(jw_extraction_data_path, "r", encoding="utf-8") as f:
        jw_extraction_data = json.load(f)
else:
    jw_extraction_data = None

def _admin_json(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regional_admin", name), encoding="utf-8") as f:
        return json.load(f)


def write_admin_course_vi(region, values):
    """regional_admin/course_vi.json[region]: Korean -> Vietnamese of every course text of this site, so /admin
    (which only has D1's ko/en) can show the course in Vietnamese. Rewritten only when it changes."""
    found = {}

    def walk(v):
        if isinstance(v, dict):
            if isinstance(v.get("ko"), str) and isinstance(v.get("vi"), str) and v["vi"] and v["ko"] not in found:
                found[v["ko"]] = v["vi"]
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(values)
    # Lines generated in the browser (vocabulary slices, reading lessons, grammar homework) that the admin course
    # stores after a sync: course_vi_extra.json, captured from the rendered [과정].
    extra_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "regional_admin", "course_vi_extra.json")
    if os.path.exists(extra_path):
        with open(extra_path, encoding="utf-8") as f:
            for ko, vi in (json.load(f).get(region) or {}).items():
                found.setdefault(ko, vi)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "regional_admin", "course_vi.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    if data.get(region) == found:
        return
    data[region] = found
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def public_teaching_guide(region):
    """Student-facing subset of regional_admin/teaching_guide.json: method labels and materials per unit."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "regional_admin", "teaching_guide.json")
    with open(path, encoding="utf-8") as fh:
        guide = json.load(fh).get(region)
    if not guide:
        return None
    def i18n(ko, extra):
        out = {"ko": ko}
        out.update(extra or {})
        return out

    labels = {m["id"]: {"label": i18n(m["label"], m.get("labelI18n")), "hint": i18n(m.get("studentHint", ""), m.get("studentHintI18n"))}
              for m in guide["methods"]}
    mats = guide.get("materialsI18n", {})

    vi_text = guide.get("viText", {})

    def entry(u):
        out = {"methods": [labels[i] for i in u["methods"]], "materials": [i18n(x, mats.get(x)) for x in u["studentMaterials"]]}
        # The class timetable: [name, minutes (halves allowed), owner A/B/assist/group (null = break), posture stand/sit/move/flex/rest, Vietnamese name or null]
        if u.get("timePlan") and all(len(p) >= 5 for p in u["timePlan"]):
            out["plan"] = [[p[0], p[1], p[2], p[4], vi_text.get(p[0].removesuffix(" (이어서)")) or vi_text.get(p[0])] + ([p[5]] if len(p)>5 else []) for p in u["timePlan"]]
            if u.get("assistant"):
                out["assistant"] = u["assistant"]
            if u.get("classNote"):
                out["note"] = u["classNote"]
        return out

    ins = guide.get("instructors") or {}
    structure = guide.get("classStructure") or {}
    return {
        "preliminary": entry(guide["preliminary"]) if guide.get("preliminary") else None,
        "units": {str(u["unit"]): entry(u) for u in guide["units"]},
        "instructors": {k: {"label": ins[k]["label"], "short": ins[k].get("short"), "substitute": ins[k].get("substitute")}
                        for k in ("A", "B", "assist", "group") if k in ins} or None,
        "structure": {"firstBlock": structure.get("firstBlock"), "break": structure.get("break"), "postures": structure.get("postures"),
                      "note": structure.get("note"), "assistantSubstitute": structure.get("assistantSubstitute")} if structure else None,
    }


def song_collection(path, expected_tracks):
    """[노래] > [오리지널 송] / [어린이 노래]: the songs of jw_original_songs_ko_vi.json / jw_childrens_songs_ko_vi.json
    (the source of truth, never edited here) in track order, with only what the page uses. The track numbers must be
    exactly expected_tracks, ids unique and every Korean title present."""
    with open(path, encoding="utf-8") as fh:
        songs = json.load(fh)["songs"]
    tracks = sorted(song["track"] for song in songs)
    assert tracks == list(expected_tracks), (path, tracks[:3], tracks[-3:], len(tracks))
    assert len({song["id"] for song in songs}) == len(songs), path
    assert all((song.get("ko") or {}).get("title") for song in songs), path

    from song_tab_links import SONG_LINKS_NOT_ON_JWORG, SONG_MEDIA_KEYS, SONG_LANGS

    def lang(song, key):
        d = song.get(key) or {}
        lines = d.get("displayLines") or d.get("lines") or []
        url = "" if (song["id"], key) in SONG_LINKS_NOT_ON_JWORG else (d.get("jwOrgUrl") or "")
        return {"title": d.get("title") or "", "lines": [str(x) for x in lines], "url": url,
                "available": d.get("available") is not False}

    # The other UI languages: the official lyrics pages of jw.org, imported by scripts/import_song_languages.py into
    # jw_songs_i18n.json (a language a song has no page in is simply absent: the page says so, it never shows another language).
    i18n = {}
    if os.path.exists("jw_songs_i18n.json"):
        with open("jw_songs_i18n.json", encoding="utf-8") as fh:
            i18n = json.load(fh)["songs"]
    lank_re = re.compile(r"[?&]lank=(pub-[a-z]+_\d+_(VIDEO|AUDIO))(?:&|$)")

    def entry(song):
        # Every learner language the page can show -- the page uses the UI language's own data, never another language's.
        langs = {}
        out = {"id": song["id"], "track": song["track"], "languages": langs}
        media = {}
        for key in ("vi", "ko"):
            if isinstance(song.get(key), dict):
                langs[key] = lang(song, key)
                m = lank_re.search(langs[key]["url"])
                if m:   # its media as data (kind + key); the page builds the finder link with the language's JW code
                    media[key] = {"kind": m.group(2), "mediaKey": m.group(1)}
                    langs[key]["url"] = ""
        for key, d in (i18n.get(song["id"]) or {}).items():
            if key in SONG_LANGS and key not in langs and d.get("available") and d.get("sections"):
                langs[key] = {"title": d.get("title") or "", "sections": d["sections"], "url": "", "available": True}
                media[key] = {"kind": d["media"]["kind"], "mediaKey": d["media"]["mediaKey"]}
        fixed = SONG_MEDIA_KEYS.get(song["id"])
        if fixed:
            # A song whose official media is given by kind + media key (OSG 1: an AUDIO): that media of each language that has
            # the song. A language imported from jw.org keeps it only when the finder page of exactly that key resolved there.
            for k in list(media):
                if k in ("vi", "ko"):
                    if langs[k]["available"] and langs[k].get("lines"):
                        media[k] = {"kind": fixed["kind"], "mediaKey": fixed["mediaKey"]}
                    else:
                        del media[k]
                elif media[k]["mediaKey"] != fixed["mediaKey"]:
                    del media[k]
            if "ko" in langs and langs["ko"]["available"] and langs["ko"].get("lines"):
                media["ko"] = {"kind": fixed["kind"], "mediaKey": fixed["mediaKey"]}
        if media:
            out["media"] = media
        for key, language in langs.items():
            fixed_language = SONG_MEDIA_KEYS.get(song["id"] + "|" + key)
            if fixed_language and language["available"] and language.get("lines"):
                media[key] = dict(fixed_language)
                out["media"] = media
                language["url"] = ""
        return out
    return [entry(song) for song in sorted(songs, key=lambda x: x["track"])]


def js_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

def empty_like(value):
    """Same-shape empty placeholder for a JW-only constant excluded from a build, so every
    render function that reads it (most have no typeof-undefined guard) sees a real, harmless
    empty value instead of a ReferenceError. See site_profiles.STRUCTURED_EMPTY_SHAPES for the
    3 nested-object constants that need more than a bare [] / {}."""
    if isinstance(value, list):
        return []
    if isinstance(value, dict):
        return {}
    return value

def contains_religious_term(entry):
    text = json.dumps(entry, ensure_ascii=False)
    return any(term in text for term in RELIGIOUS_FILTER_TERMS)

def strip_religious_entries(value):
    """For the handful of otherwise-general word/sentence banks that have a few individually
    embedded religious vocabulary items mixed in (see site_profiles.py docstring), drops just
    those entries rather than excluding the whole constant -- even when they sit several levels
    deep (e.g. RHYME_GROUPS[i]['families'][j]['words'][k], NORTH_SOUTH_DIFFS[i]['examples'][j]).
    Recurses bottom-up: children are cleaned first, then a list drops any item whose (already-
    cleaned) content still contains a banned term. This means only the exact leaf entry with
    religious content is removed, never its unrelated siblings or parent group."""
    if isinstance(value, dict):
        return {k: strip_religious_entries(v) for k, v in value.items()}
    if isinstance(value, list):
        cleaned = [strip_religious_entries(item) for item in value]
        return [item for item in cleaned if not contains_religious_term(item)]
    return value

def scrub_note_fields(value):
    """NUM_LARGE's otherwise-general Vietnamese-number reading list has exactly one entry
    (num=1000) whose supplementary 'note' field references the JW "New World Translation"
    Bible/"our publications" by name -- unlike the word-bank leaks above, dropping the whole
    entry would lose a common, useful number ("1,000") from a general build for one incidental
    sentence. Null out just a contaminated 'note' value; keep num/reading/every other field."""
    if isinstance(value, list):
        return [scrub_note_fields(item) for item in value]
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k == "note" and v is not None and contains_religious_term(v):
                out[k] = None
            else:
                out[k] = scrub_note_fields(v)
        return out
    return value

def filter_general_curriculum(welcome, phases, weeks):
    """Keep the language-learning course in GENERAL while removing JW-only study items."""
    blocked_terms = (
        "행누", "랑제", "졸업", "집회", "봉사", "회중", "성서 연구", "파수대", "연설",
        "제공", "성경 책명", "성서 책명", "성경 찾기", "성경구절", "노래", "신권", "인명", "기도 준비",
    )
    blocked_links = {
        ("sentence", "wt"),
        ("wizard", "talks"),
        ("vocab", "theo"),
        ("vocab", "names"),
        ("bible", "books"),
        ("curriculum", "song"),
        ("curriculum", "prayer"),
    }

    # Every subtab GENERAL's HTML drops (site_profiles.NON_JW_HTML_REMOVALS) is also a dead
    # course shortcut target there.
    from site_profiles import NON_JW_HTML_REMOVALS
    for removal in NON_JW_HTML_REMOVALS["subtabs"]:
        for value in removal["values"]:
            blocked_links.add((removal["attr"][len("data-"):], value))

    def is_blocked(item):
        link = item.get("link") or {}
        if (link.get("subAttr"), link.get("subVal")) in blocked_links:
            return True
        return any(term in json.dumps(item, ensure_ascii=False) for term in blocked_terms)

    filtered_welcome = dict(welcome)
    filtered_welcome["body"] = [
        body for body in welcome.get("body", [])
        if not any(term in json.dumps(body, ensure_ascii=False) for term in blocked_terms)
    ]
    filtered_phases = []
    for phase in phases:
        filtered_body = [
            body for body in phase.get("body", [])
            if not any(term in json.dumps(body, ensure_ascii=False) for term in blocked_terms)
        ]
        if filtered_body:
            kept_phase = dict(phase)
            kept_phase["body"] = filtered_body
            filtered_phases.append(kept_phase)
    filtered_weeks = []
    for week in weeks:
        kept_week = dict(week)
        for field in ("title", "note"):
            if field in kept_week and any(term in json.dumps(kept_week[field], ensure_ascii=False) for term in blocked_terms):
                kept_week.pop(field)
        kept_week["items"] = [item for item in week.get("items", []) if not is_blocked(item)]
        filtered_weeks.append(kept_week)
    return filtered_welcome, filtered_phases, filtered_weeks

_GRAMMAR_JOINS = None


def general_pdf_grammar_joins(pdf_learning):
    """Same result for every profile (computed once per build run)."""
    global _GRAMMAR_JOINS
    if _GRAMMAR_JOINS is None:
        from general_pdf_layout import build_grammar_joins
        korean = [r["ko"] for pub in (enjoy_life_forever_data, love_people_full_data, watchtower_full_data)
                  for u in pub["units"] for r in u["rows"] if r.get("ko")]
        korean += [r["translations"].get("ko", "") for r in pdf_learning.get("sentences") or []]
        _GRAMMAR_JOINS = build_grammar_joins(pdf_learning.get("grammar") or [], korean)
    return _GRAMMAR_JOINS


def build_data_js(site):
    # One source of truth for all three profiles: GENERAL is the slim profile (JW publication
    # data excluded/filtered); JW gets everything; JEONJU = JW's full data set + its own event
    # layer appended below (GENERAL subset ⊂ JW profile ⊂ JEONJU profile -- jeonju is not
    # "general + event", it inherits the full JW content set unchanged).
    exclude = JW_ONLY_CONSTS if site == "general" else set()
    filter_general = site == "general"
    general_curriculum_names = {"CURR_WELCOME", "CURR_PHASES", "CURR_WEEKS", "CURR_ASSIGNMENTS"}

    def emit(name, value):
        if name in exclude and not (filter_general and name in general_curriculum_names):
            value = STRUCTURED_EMPTY_SHAPES.get(name, empty_like(value))
        elif filter_general and name in GENERAL_CONSTS_NEEDING_ENTRY_FILTER:
            value = strip_religious_entries(value)
        return f"const {name} = {js_json(value)};\n"

    parts = ["\n"]
    parts.append(emit("CASES", app_data))
    # [어휘] source lists are emitted with the curated zh_cn/cs/hu/id meanings (word_meanings_extended.py) filled
    # in on a copy; the lists themselves stay as loaded, so UNIFIED_WORDS below is built from the originals.
    parts.append(emit("VOCAB_CHAIN", with_extended_meanings("VOCAB_CHAIN", vocab_chain)))
    parts.append(emit("VOCAB_GROUPS", with_extended_meanings("VOCAB_GROUPS", vocab_groups)))
    parts.append(emit("VOCAB_THEO", with_extended_meanings("VOCAB_THEO", vocab_theo)))
    parts.append(emit("FREQ_VOCAB", with_extended_meanings("FREQ_VOCAB", freq_vocab)))
    parts.append(emit("RHYME_GROUPS", with_extended_meanings("RHYME_GROUPS", RHYME_GROUPS)))
    parts.append(emit("WORD_ORDER_REVERSED_EXTRA", with_extended_meanings("WORD_ORDER_REVERSED_EXTRA", WORD_ORDER_REVERSED_EXTRA)))
    parts.append(emit("TONE_ZH_CORR", TONE_ZH_CORR))
    parts.append(emit("TONES", TONES))
    parts.append(emit("ALPHABET", ALPHABET))
    parts.append(emit("ALPHABET_NOTE", ALPHABET_NOTE))
    parts.append(emit("CONS_SIMPLE", CONSONANTS_SIMPLE))
    parts.append(emit("CONS_COMPLEX", CONSONANTS_COMPLEX))
    parts.append(emit("VOW_SIMPLE", VOWELS_SIMPLE))
    parts.append(emit("VOW_COMPLEX", VOWELS_COMPLEX))
    parts.append(emit("HANOI_CHART", HANOI_CHART))
    parts.append(emit("SAIGON_CHART", SAIGON_CHART))
    parts.append(emit("TELEX_GUIDE", TELEX_GUIDE))
    parts.append(emit("HANOI_EXAMPLES", HANOI_EXAMPLES))
    with open(os.path.join(os.path.dirname(__file__), "lyric_meanings_ko.json"), encoding="utf-8") as fh:
        lyric_meanings = json.load(fh)
    parts.append(emit("LYRIC_MEANINGS_KO", {r["vi"]: r["ko"] for r in lyric_meanings["entries"]}))
    with open(os.path.join(os.path.dirname(__file__), "lyric_meanings_approved_ko.json"), encoding="utf-8") as fh:
        lyric_approved = json.load(fh)
    parts.append(emit("LYRIC_MEANINGS_APPROVED_KO", {r["vi"]: r["ko"] for r in lyric_approved["entries"]}))
    with open(os.path.join(os.path.dirname(__file__), "lyric_meanings_predicate_ko.json"), encoding="utf-8") as fh:
        lyric_predicate = json.load(fh)
    parts.append(emit("LYRIC_MEANINGS_PREDICATE_KO", {r["vi"]: r["ko"] for r in lyric_predicate["entries"]}))
    with open(os.path.join(os.path.dirname(__file__), "vietnamese_terminology_dict.json"), encoding="utf-8") as fh:
        term_dict = json.load(fh)
    parts.append(emit("VIET_TERMINOLOGY_DICT", {r["vi"]: r["ko"] for r in term_dict["entries"]}))
    multi_dict_file = os.path.join(os.path.dirname(__file__), "multilingual_terminology_dict.json")
    if os.path.exists(multi_dict_file):
        with open(multi_dict_file, encoding="utf-8") as fh:
            multi_dict = json.load(fh)
        # 12-language standard ordering: A: vi, B: cs, C: zh_cn, D: zh, E: en, F: fr, G: de, H: hu, I: id, J: ja, K: ko, L: pl
        ORDERED_LANGS = ("vi", "cs", "zh_cn", "zh", "en", "fr", "de", "hu", "id", "ja", "ko", "pl")
        mdict_emitted = {}
        for r in multi_dict["entries"]:
            mdict_emitted[r["vi"]] = {l: r[l] for l in ORDERED_LANGS if r.get(l)}
        parts.append(emit("VIET_MULTILINGUAL_DICT", mdict_emitted))
    parts.append(emit("NS_DIFFS", NORTH_SOUTH_DIFFS))
    parts.append(emit("NS_NOTE", NORTH_SOUTH_NOTE))
    parts.append(emit("NS_EXTRA_NOTES", NORTH_SOUTH_EXTRA_NOTES))
    parts.append(emit("PRON_COMPARISON", build_pron_comparison()))
    parts.append(emit("TTS_GUIDE", {"order": TTS_GUIDE_ORDER, "langs": TTS_GUIDE}))
    parts.append(emit("BIBLE_OT", BIBLE_BOOKS_OT))
    parts.append(emit("BIBLE_NT", BIBLE_BOOKS_NT))
    if os.path.exists(os.path.join(os.path.dirname(__file__), "bible_cited_verses.json")):
        with open(os.path.join(os.path.dirname(__file__), "bible_cited_verses.json"), encoding="utf-8") as fh:
            parts.append(emit("BIBLE_CITED_VERSES", json.load(fh)))
    try:
        from circuit_assembly_data import CIRCUIT_ASSEMBLIES
        parts.append(emit("CIRCUIT_ASSEMBLY_PROGRAMS", CIRCUIT_ASSEMBLIES))
    except Exception as e:
        print("Warning loading circuit_assembly_data:", e)
    parts.append(emit("NUM_BASIC", NUMBERS_BASIC))
    parts.append(emit("NUM_TEEN", NUMBERS_TEEN))
    parts.append(emit("NUM_TENS", NUMBERS_TENS))
    parts.append(emit("NUM_TENS_NOTE", NUMBERS_TENS_NOTE))
    parts.append(emit("NUM_HUNDREDS", NUMBERS_HUNDREDS))
    parts.append(emit("NUM_LARGE", scrub_note_fields(NUMBERS_LARGE) if filter_general else NUMBERS_LARGE))
    parts.append(emit("NUM_SPECIAL", NUMBERS_SPECIAL))
    parts.append(emit("NUM_FORMAT_NOTE", NUMBER_FORMAT_NOTE))
    parts.append(emit("NUM_DECIMAL_EXAMPLE", NUMBER_DECIMAL_EXAMPLE))
    parts.append(emit("TONE_PAIRS", TONE_PAIRS))
    parts.append(emit("GRAMMAR_INTRO", GRAMMAR_INTRO))
    parts.append(emit("GRAMMAR_UNITS", GRAMMAR_UNITS))
    parts.append(emit("SB_PRONOUNS", SB_PRONOUNS))
    parts.append(emit("SB_NOUN_SUBJECTS", SB_NOUN_SUBJECTS))
    parts.append(emit("SB_INTRANS_VERBS", SB_INTRANS_VERBS))
    parts.append(emit("SB_TRANS_VERBS", SB_TRANS_VERBS))
    parts.append(emit("SB_AUX_VERBS", SB_AUX_VERBS))
    parts.append(emit("SB_OBJECT_NOUNS", SB_OBJECT_NOUNS))
    parts.append(emit("SB_ADJECTIVES", SB_ADJECTIVES))
    parts.append(emit("SB_CONNECTIVES", SB_CONNECTIVES))
    parts.append(emit("SB_TIME_ADV", SB_TIME_ADV))
    parts.append(emit("SB_PLACE_ADV", SB_PLACE_ADV))
    parts.append(emit("SB_MANNER_ADV", SB_MANNER_ADV))
    parts.append(emit("SB_SENTENCE_TYPES", SB_SENTENCE_TYPES))
    parts.append(emit("SB_WH_WORDS", SB_WH_WORDS))
    parts.append(emit("SB_COMPLEMENT_NOUNS", SB_COMPLEMENT_NOUNS))
    parts.append(emit("SB_PREPOSITIONS", SB_PREPOSITIONS))
    curr_welcome = WELCOME_TEXT
    curr_phases = COURSE_PHASES
    curr_weeks = WEEK16_TOC
    curr_assignments = WEEKLY_ASSIGNMENTS

    if site == "jeonju":
        import jeonju_data
        from regional_admin.course_songs import write_course_songs
        write_course_songs()
        if getattr(jeonju_data, "JEONJU_CURR_WELCOME", None) is not None:
            curr_welcome = jeonju_data.JEONJU_CURR_WELCOME
        if getattr(jeonju_data, "JEONJU_CURR_PHASES", None) is not None:
            curr_phases = jeonju_data.JEONJU_CURR_PHASES
        if getattr(jeonju_data, "JEONJU_CURR_WEEKS", None) is not None:
            curr_weeks = jeonju_data.JEONJU_CURR_WEEKS
        if getattr(jeonju_data, "JEONJU_CURR_ASSIGNMENTS", None) is not None:
            curr_assignments = jeonju_data.JEONJU_CURR_ASSIGNMENTS
    elif site == "ulsan":
        import ulsan_data
        if getattr(ulsan_data, "ULSAN_CURR_WELCOME", None) is not None:
            curr_welcome = ulsan_data.ULSAN_CURR_WELCOME
        if getattr(ulsan_data, "ULSAN_CURR_PHASES", None) is not None:
            curr_phases = ulsan_data.ULSAN_CURR_PHASES
        if getattr(ulsan_data, "ULSAN_CURR_WEEKS", None) is not None:
            curr_weeks = ulsan_data.ULSAN_CURR_WEEKS
        if getattr(ulsan_data, "ULSAN_CURR_ASSIGNMENTS", None) is not None:
            curr_assignments = ulsan_data.ULSAN_CURR_ASSIGNMENTS

    if filter_general:
        curr_welcome, curr_phases, curr_weeks = filter_general_curriculum(
            curr_welcome, curr_phases, curr_weeks
        )
        curr_assignments = []
        # GENERAL shows no class welcome ("...학습반에 오신 여러분을 환영합니다") at all.
        curr_welcome, curr_phases = {"title": None, "body": []}, []
        curr_weeks = [dict(w, title=None) if w.get("week") == 0 else w for w in curr_weeks]

    # General materials spread over the 16 course weeks (see course_materials.py). ULSAN's static
    # weeks are intentionally empty (its course is configured through the regional admin), so it
    # is left alone; GENERAL gets no neighbor dialogues (JW content).
    if site != "ulsan":
        from jw_extraction.engine import ExtractionEngine as GeneralPdfEngine
        general_pdf_rows = GeneralPdfEngine(profile="general").load_general_output()["learningData"]
        material_counts = {
            "daily": len(DAILY_CONVERSATIONS),
            "culture": len(CULTURE_ARTICLES),
            "pdf_sentence": len(general_pdf_rows.get("sentences") or []),
            "pdf_grammar": len(general_pdf_rows.get("grammar") or []),
        }
        if site != "general":
            material_counts["neighbor"] = len(NEIGHBOR_CONVERSATIONS)
        curr_weeks, curr_assignments = add_general_materials(curr_weeks, curr_assignments, material_counts)
        course_grammar = grammar_plan(material_counts) if curr_assignments else None
    else:
        course_grammar = None
    if site == "jw":
        curr_weeks, curr_assignments = remove_jw_event_items(curr_weeks, curr_assignments)

    # Every course text in all 12 UI languages (course_i18n.py); a course line that still misses a
    # language stops the build rather than rendering blank.
    course_missing = set()
    curr_welcome, curr_phases, curr_weeks, curr_assignments = (
        complete_course_texts(v, course_missing) for v in (curr_welcome, curr_phases, curr_weeks, curr_assignments)
    )
    if course_missing:
        raise SystemExit("[%s] course texts without a translation: %r" % (site, sorted(course_missing)[:20]))
    parts.append(emit("CURR_WELCOME", curr_welcome))
    parts.append(emit("CURR_PHASES", curr_phases))
    parts.append(emit("CURR_WEEKS", curr_weeks))
    parts.append(emit("CURR_ASSIGNMENTS", curr_assignments))
    # [일반 문법] range per class week; app_logic.js adds its review/preview to every homework week.
    parts.append(emit("COURSE_GRAMMAR", course_grammar))
    parts.append(emit("CULTURE_ARTICLES", CULTURE_ARTICLES))
    parts.append(emit("USAGE_GUIDE_COMMON", USAGE_GUIDE_COMMON))
    parts.append(emit("USAGE_GUIDE_TABS", USAGE_GUIDE_TABS))
    parts.append(emit("OFFER_TALKS", OFFER_TALKS))
    parts.append(emit("KINGDOM_SONGS", KINGDOM_SONGS))
    parts.append(emit("PRAYER_TEMPLATE", PRAYER_TEMPLATE))
    parts.append(emit("NEIGHBOR_CONVERSATIONS", NEIGHBOR_CONVERSATIONS))
    parts.append(emit("DAILY_CONVERSATIONS", DAILY_CONVERSATIONS))
    parts.append(emit("LFF_CONVERSATIONS", LFF_CONVERSATIONS))
    parts.append(emit("LPD_LESSONS", LPD_LESSONS))
    parts.append(emit("BIBLE_NAMES", with_extended_meanings("BIBLE_NAMES", BIBLE_NAMES)))
    parts.append(emit("BASIC_WORD_GROUPS", with_extended_meanings("BASIC_WORD_GROUPS", BASIC_WORD_GROUPS)))
    parts.append(emit("ANTONYM_PAIRS", with_extended_meanings("ANTONYM_PAIRS", ANTONYM_PAIRS)))
    parts.append(emit("SENT_GEN_INTRO", SENTENCE_GEN_INTRO))
    parts.append(emit("SENT_GEN_BANK", SENTENCE_GEN_BANK))
    parts.append(emit("SENT_GEN_STAGES", SENTENCE_GEN_STAGES))
    parts.append(emit("GX_CONNECTIVES", CONNECTIVES))
    parts.append(emit("GX_MOTION_VERBS", MOTION_VERBS))
    parts.append(emit("GX_POS_PREPS", POSITION_PREPS))
    parts.append(emit("GX_POS_EXAMPLES", POSITION_EXAMPLES))
    parts.append(emit("GX_DIRECTION_DIALOGUES", DIRECTION_DIALOGUES))
    parts.append(emit("GRAMMAR_DICT", GRAMMAR_DICT))
    parts.append(emit("DIALECT_WORDS", with_extended_meanings("DIALECT_WORDS", DIALECT_WORDS)))
    parts.append(emit("CAL_MONTHS", MONTHS))
    parts.append(emit("CAL_DAYS", DAYS))
    parts.append(emit("CAL_SEASONS", SEASONS))
    parts.append(emit("CAL_DATES", DATES))
    parts.append(emit("CAL_DATE_ORDER_NOTE", DATE_ORDER_NOTE))
    parts.append(emit("CAL_DATE_MONG_NOTE", DATE_MONG_NOTE))
    parts.append(emit("CAL_YEAR_LE_NOTE", YEAR_LE_NOTE))
    parts.append(emit("TIME_ORDER_NOTE", TIME_ORDER_NOTE))
    parts.append(emit("TIME_RUOI_KEM_NOTE", TIME_RUOI_KEM_NOTE))
    parts.append(emit("TIME_PERIODS", TIME_PERIODS))
    parts.append(emit("TIME_HOURS", TIME_HOURS))
    parts.append(emit("TIME_EXAMPLES", TIME_EXAMPLES))
    parts.append(emit("VOCAB_PLAN", VOCAB_PLAN))
    parts.append(emit("WATCHTOWER_VOCAB", WATCHTOWER_VOCAB))
    parts.append(emit("ENJOY_LIFE_FOREVER", enjoy_life_forever_data))
    parts.append(emit("LOVE_PEOPLE_FULL", love_people_full_data))
    parts.append(emit("WATCHTOWER_FULL", watchtower_full_data))

    corpus_text = gather_learning_corpus(
        site, DAILY_CONVERSATIONS, OFFER_TALKS, NEIGHBOR_CONVERSATIONS,
        LFF_CONVERSATIONS, LPD_LESSONS, WATCHTOWER_VOCAB,
        GRAMMAR_INTRO, GRAMMAR_UNITS, GRAMMAR_DICT,
        CONNECTIVES, MOTION_VERBS, POSITION_EXAMPLES, DIRECTION_DIALOGUES,
        GRAMMAR_A1_A2_PATTERNS, GRAMMAR_B1_B2_PATTERNS, CULTURE_ARTICLES
    )
    unified_words = build_unified_words(
        site, BASIC_WORD_GROUPS, freq_vocab, vocab_theo, BIBLE_NAMES,
        RHYME_GROUPS, WORD_ORDER_REVERSED_EXTRA, vocab_groups, ANTONYM_PAIRS,
        USER_NEW_WORDS, corpus_text, RELIGIOUS_FILTER_TERMS,
        dialect_words=DIALECT_WORDS
    )
    n_sorted_words = len(unified_words)   # the dictionary-ordered part; merge_pdf_words appends its own entries after it
    from jw_extraction.engine import ExtractionEngine
    from general_pdf_data import merge_pdf_words
    pdf_learning = ExtractionEngine(profile="general").load_general_output()["learningData"]
    unified_words = merge_pdf_words(unified_words, pdf_learning["words"])
    # [단어] source tags (JW sites only): the Watchtower study words are all [단어] entries tagged WT; a word that occurs in the
    # Watchtower study material gets WT, one in Enjoy Life Forever gets 행누 (after the PDF merge: PDF-source words count too).
    def unit_rows_vi(pub):
        return [r.get("vi") for u in (pub or {}).get("units", []) for r in u.get("rows", []) if r.get("vi")]
    wt_texts = unit_rows_vi(watchtower_full_data) + [x for wk in WATCHTOWER_VOCAB for w in wk["words"] for x in (w["vi"], w.get("example"))]
    unified_words = add_source_words(unified_words, n_sorted_words, site, WATCHTOWER_VOCAB,
                                     {"WT": wt_texts, "행누": unit_rows_vi(enjoy_life_forever_data)}, corpus_text)
    # Curated zh_cn/cs/hu/id meanings per "vi|ko" sense; fills missing languages only.
    apply_extended_meanings(unified_words)
    parts.append(emit("GENERAL_PDF", pdf_learning))
    # The PDF source only has vi/ko; GENERAL_PDF stays exactly as extracted. Machine translations of its
    # sentences (keyed by sentence id, never "ko"/"vi") are a separate constant.
    parts.append(emit("GENERAL_PDF_AI_TRANSLATIONS", GENERAL_PDF_SENTENCE_AI_TRANSLATIONS))
    # Machine translations of the [일반 문법] sections ("<grammar id>#<section index>" -> lang -> {t, b}); the
    # Vietnamese inside each text is marked with ⟦ ⟧. Source grammar records stay as extracted.
    with open("general_pdf_grammar_ai_translations.json", encoding="utf-8") as f:
        parts.append(emit("GENERAL_PDF_GRAMMAR_AI", json.load(f)))
    # Display-only line joins for the grammar pages' wrapped Korean prose (general_pdf_layout.py); the
    # Korean word statistics come from text without line wraps. The records themselves stay as extracted.
    parts.append(emit("GENERAL_PDF_GRAMMAR_JOINS", general_pdf_grammar_joins(pdf_learning)))
    # Display-only line corrections requested for [일반 문법] (general_pdf_edits.py); checked against the records.
    from general_pdf_edits import check_general_pdf_edits, check_general_pdf_titles
    parts.append(emit("GENERAL_PDF_GRAMMAR_EDITS", check_general_pdf_edits(pdf_learning["grammar"], general_pdf_grammar_joins(pdf_learning))))
    parts.append(emit("GENERAL_PDF_GRAMMAR_TITLES", check_general_pdf_titles(pdf_learning["grammar"])))
    parts.append(emit("UNIFIED_WORDS", unified_words))
    parts.append(emit("GRAMMAR_A1_A2_PATTERNS", GRAMMAR_A1_A2_PATTERNS))
    parts.append(emit("GRAMMAR_B1_B2_PATTERNS", GRAMMAR_B1_B2_PATTERNS))
    parts.append(emit("JW_EXTRACTION_DATA", jw_extraction_data))

    if site == "jw":
        # JW shows the course content without calendar dates (dates belong to the regional sites).
        parts.append(emit("JW_COURSE_DATE_LABELS", {k: f"{k + 1}주" for k in range(16)}))
        parts.append(emit("JW_COURSE_BREAK_LABELS", {
            "-1.5": "방학",
            "-2.5": "천안 베트남어 순회대회 파이오니아 모임",
            "-3.5": "군산 한국어 순회대회"
        }))
    elif site == "jeonju":
        import jeonju_data
        parts.append(emit("JEONJU_INFO", jeonju_data.JEONJU_INFO))
        parts.append(emit("JEONJU_WEEKS", getattr(jeonju_data, "JEONJU_WEEKS", [])))
        parts.append(emit("CLASS_ROSTER", jeonju_data.JEONJU_CLASS_ROSTER))
        parts.append(emit("TEMP_STUDY_GROUPS", getattr(jeonju_data, "JEONJU_TEMP_STUDY_GROUPS", None)))
        parts.append(emit("STUDY_GROUPS", jeonju_data.JEONJU_STUDY_GROUPS))
        parts.append(emit("INSTRUCTOR_INTERVIEWS", jeonju_data.JEONJU_INTERVIEWS))
        parts.append(emit("CULTURE_JW_ARTICLES", jeonju_data.JEONJU_CULTURE_JW_ARTICLES))
        parts.append(emit("JEONJU_MWB_PROGRAMS", getattr(jeonju_data, "JEONJU_MWB_PROGRAMS", [])))
        # [발음] > [설정] "홈 화면에 추가" guide: JEONJU only, named after this profile's own title and domain.
        from site_profiles import SITES as _SITES
        parts.append(emit("HOME_SCREEN_GUIDE", home_screen_guide(_SITES["jeonju"]["title"], "https://" + _SITES["jeonju"]["domain"])))
        parts.append(emit("REGIONAL_SCHEDULE", {
            "preliminaryMeetingDate": jeonju_data.JEONJU_PRELIMINARY_DATE,
            "courseStartDate": jeonju_data.JEONJU_COURSE_START_DATE,
            "courseEndDate": jeonju_data.JEONJU_COURSE_END_DATE,
            "intervalDays": jeonju_data.JEONJU_INTERVAL_DAYS,
            "cancellations": jeonju_data.JEONJU_CANCELLATIONS,
            "reschedules": jeonju_data.JEONJU_RESCHEDULES,
            "prayers": jeonju_data.JEONJU_PRAYERS,
            "songs": jeonju_data.JEONJU_SONGS,
            "breakAssignments": jeonju_data.JEONJU_BREAK_ASSIGNMENTS,
            "prelimItemsToWeek1": jeonju_data.JEONJU_PRELIM_ITEMS_TO_WEEK1,
            "lastWeekOnly": jeonju_data.JEONJU_LAST_WEEK_ONLY,
            "classScope": jeonju_data.JEONJU_CLASS_SCOPE,
            "dailyTasks": jeonju_data.JEONJU_DAILY_TASKS,
        }))
        # Teaching methods + student materials per source unit (regional_admin/teaching_guide.json, the same
        # file the /admin teacher's guide shows); students see only the method names and what to bring.
        parts.append(emit("JEONJU_TEACHING_GUIDE", public_teaching_guide("jeonju")))
        # Vietnamese for admin-added course items, and ko->vi of every course text for the /admin Vietnamese view.
        parts.append(emit("LIVE_COURSE_I18N", _admin_json("course_live_i18n.json")))
        write_admin_course_vi("jeonju", [curr_welcome, curr_phases, curr_weeks, curr_assignments])
        parts.append(emit("LIVE_COURSE_VI", _admin_json("course_vi.json").get("jeonju", {})))
        # [과정] vocabulary: one stream over the whole [어휘] tab, cut against the real calendar in app_logic.js.
        from course_vocab_plan import course_vocab
        parts.append(emit("COURSE_VOCAB", course_vocab([curr_weeks, curr_assignments], unified_words)))
    elif site == "ulsan":
        import ulsan_data
        parts.append(emit("ULSAN_INFO", ulsan_data.ULSAN_INFO))
        parts.append(emit("ULSAN_WEEKS", getattr(ulsan_data, "ULSAN_WEEKS", [])))
        parts.append(emit("REGIONAL_SCHEDULE", {
            "preliminaryMeetingDate": ulsan_data.ULSAN_PRELIMINARY_DATE,
            "courseStartDate": ulsan_data.ULSAN_COURSE_START_DATE,
            "courseEndDate": ulsan_data.ULSAN_COURSE_END_DATE,
            "intervalDays": ulsan_data.ULSAN_INTERVAL_DAYS,
            "cancellations": ulsan_data.ULSAN_CANCELLATIONS,
        }))

    data_js = "".join(parts)

    if site == "general":
        data_js += "const SONGS_DATA = [];\nconst SONG_MEANINGS = {};\nconst KID_SONGS = null;\nconst SONG_MEDIA = null;\nconst SONG_TIMING_COPY = {};\nconst CHOIR_OSG = null;\nconst KID_SONG_TRACKS = null;\nconst ORIGINAL_SONGS = null;\nconst CHILDREN_SONGS = null;\n"
    else:
        # jw, jeonju, and ulsan get the full, identical Kingdom Songs source (same file, same
        # content) -- regional profiles are JW's full data set plus their own event layer.
        songs_data_js = open("songs_data.js", encoding="utf-8").read()
        song_meanings_js = open("song_meanings.js", encoding="utf-8").read()
        data_js += "\n" + songs_data_js + "\n" + song_meanings_js + "\n"
        data_js += open("song_vocal_segments.js", encoding="utf-8").read() + "\n"
        # 「여호와의 친구가 되세요」 songs: titles and jw.org links (kid_songs_data.json); lyric lines are filled only
        # from the instructor's own spreadsheet, never typed in here.
        # The jw.org page addresses of that file ("url", "collectionUrl": article pages, not jwlshare finder links) are
        # provenance only and no screen links to them, so they are not shipped: every jw.org address in the built
        # page is a finder link (tests/test_jw_org_badges.js).
        with open("kid_songs_data.json", encoding="utf-8") as fh:
            kid_songs = json.load(fh)

        def _without_page_urls(node):
            if isinstance(node, dict):
                return {k: _without_page_urls(v) for k, v in node.items() if k not in ("url", "collectionUrl")}
            if isinstance(node, list):
                return [_without_page_urls(v) for v in node]
            return node
        data_js += "const KID_SONGS = " + json.dumps(_without_page_urls(kid_songs), ensure_ascii=False) + ";\n"
        # Song media that exist on jw.org per UI language (song_media_data.py): children's video/audio and choir
        # recordings of songs 1-163, and the jw.org track of each 「여호와의 친구가 되세요」 song.
        from song_media_data import SONG_MEDIA, KID_SONG_TRACKS, CHOIR_OSG

        def _numbers(spec):
            out = []
            for part in filter(None, spec.split(",")):
                a, _, b = part.partition("-")
                out.extend(range(int(a), int(b or a) + 1))
            return out
        song_media = {kind: {lang: _numbers(spec) for lang, spec in langs.items()} for kind, langs in SONG_MEDIA.items()}
        # [노래] > [오리지널 송] (117, OSG 1-117) and [어린이 노래] (36: the pk special song 0 and PKON 1-35).
        data_js += "const ORIGINAL_SONGS = " + js_json(song_collection("jw_original_songs_ko_vi.json", range(1, 118))) + ";\n"
        data_js += "const CHILDREN_SONGS = " + js_json(song_collection("jw_childrens_songs_ko_vi.json", range(0, 36))) + ";\n"
        data_js += "const SONG_MEDIA = " + json.dumps(song_media, separators=(",", ":")) + ";\n"
        # line timing one language borrows from another language's recording of the same song (song_timing_copy.json, user-authorized)
        with open("song_timing_copy.json", encoding="utf-8") as fh:
            timing_copy = {k: v for k, v in json.load(fh).items() if not k.startswith("_")}
        data_js += "const SONG_TIMING_COPY = " + json.dumps(timing_copy, separators=(",", ":")) + ";\n"
        for name, path in (("ORIGINAL_SEGMENT_PARAGRAPHS", "scripts/data/original_segment_paragraphs.json"),
                           ("ORIGINAL_SEGMENT_CUE_BINDINGS", "scripts/data/original_segment_cue_bindings.json"),
                           ("ORIGINAL_SEGMENT_MANUAL", "scripts/data/original_segment_manual.json")):
            with open(path, encoding="utf-8") as fh:
                data_js += "const " + name + " = " + js_json(json.load(fh)) + ";\n"
        # JW choir recordings (jw.org pub-osg) of some 왕국 노래: an explicit song -> osg track table plus the languages
        # whose finder link opens (scripts/song_choir_media.py); never computed from the song number.
        choir_osg = {"tracks": {str(k): v for k, v in CHOIR_OSG["tracks"].items()},
                     "audio": {lang: _numbers(spec) for lang, spec in CHOIR_OSG["audio"].items()},
                     "video": {lang: _numbers(spec) for lang, spec in CHOIR_OSG["video"].items()}}
        data_js += "const CHOIR_OSG = " + json.dumps(choir_osg, separators=(",", ":")) + ";\n"
        data_js += "const KID_SONG_TRACKS = " + json.dumps({str(k): v for k, v in KID_SONG_TRACKS.items()}, separators=(",", ":")) + ";\n"

    return data_js

_JW_REFERENCE = None


def jw_sentence_reference():
    """The JW site's [문장] sentence data (LFF, LPD lessons, WT vocabulary examples) as a lookup for the
    target sites' unpaired sentences (target_reference.py); built once per run."""
    global _JW_REFERENCE
    if _JW_REFERENCE is None:
        from target_reference import Reference, jw_sentence_units
        _JW_REFERENCE = Reference(jw_sentence_units(LFF_CONVERSATIONS, LPD_LESSONS, WATCHTOWER_VOCAB))
    return _JW_REFERENCE


def build_target_data_js(site):
    """Data block of a target-language site (site_profiles.SITES[site]["engine"] == "target"): only
    the target engine's constants. None of the Vietnamese app's constants are shipped; the runtime
    never reaches the Vietnamese modules on these sites (see app_logic.js TARGET ENGINE)."""
    from target_content import (build_target_corpus, build_target_site, build_target_tts_guide,
                                TARGET_UI_TEXT, target_ui_text_check, js)
    from target_sources import source_meta_for
    target_ui_text_check()
    songs_js = open("songs_data.js", encoding="utf-8").read()
    marker = "const SONGS_DATA = "
    songs, _ = json.JSONDecoder().raw_decode(songs_js[songs_js.index(marker) + len(marker):])
    sources = {
        "elf": enjoy_life_forever_data,
        "lpd": love_people_full_data,
        "wt": watchtower_full_data,
        "songs": songs,
        "neighbor": NEIGHBOR_CONVERSATIONS,
    }
    corpus = build_target_corpus(site, sources, reference=jw_sentence_reference())
    parts = [
        "\n",
        "const TARGET_SITE = %s;\n" % js(build_target_site(site, corpus)),
        "const TARGET_UI_TEXT = %s;\n" % js(TARGET_UI_TEXT),
        "const TARGET_TTS_GUIDE = %s;\n" % js(build_target_tts_guide(site, TTS_GUIDE, TTS_GUIDE_ORDER)),
        # Source names (target_sources.py) are their own constant: renaming a source never changes the
        # content constants below.
        "const TARGET_SOURCE_META = %s;\n" % js(source_meta_for([src["id"] for src in corpus])),
    ]
    # One declaration per content source keeps every data chunk well under the per-file limit.
    for src in corpus:
        parts.append("const TARGET_CORPUS_%s = %s;\n" % (src["id"].upper(), js(src)))
    parts.append("const TARGET_CORPUS = [%s];\n" % ", ".join("TARGET_CORPUS_" + src["id"].upper() for src in corpus))
    return "".join(parts)


if __name__ == "__main__":
    from site_profiles import PRODUCTS, SITES, SITE_IDS, data_block_name

    parser = argparse.ArgumentParser()
    parser.add_argument("--product", choices=list(PRODUCTS.keys()), default="vietnamese",
                         help="Deprecated: the learning language now comes from each site's target_language "
                              "(site_profiles.SITES); kept so existing build commands keep working.")
    parser.add_argument("--site", "--profile", dest="site", choices=SITE_IDS + ["all", "all-vietnamese"], default="general",
                         help="Site to build (site_profiles.SITES), 'all-vietnamese' (general, jw, jeonju, ulsan) or "
                              "'all' (every site). --site is kept as an alias for --profile; default general "
                              "(the GENERAL Pages project's build).")
    args = parser.parse_args()

    if args.product != "vietnamese":
        raise SystemExit(f"--product {args.product!r}: choose a site with --profile instead (site_profiles.SITES).")

    if args.site == "all":
        sites = SITE_IDS
    elif args.site == "all-vietnamese":
        sites = [s for s in SITE_IDS if SITES[s]["engine"] == "vietnamese"]
    else:
        sites = [args.site]
    for s in sites:
        data_js = build_data_js(s) if SITES[s]["engine"] == "vietnamese" else build_target_data_js(s)
        out_name = data_block_name(s)
        open(out_name, "w", encoding="utf-8").write(data_js)
        print(f"[{SITES[s]['target_language']}/{s}] data block bytes:", len(data_js), "->", out_name)
