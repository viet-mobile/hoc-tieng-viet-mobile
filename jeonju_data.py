# -*- coding: utf-8 -*-
"""
전주 베트남어 학습반 (Jeonju Vietnamese class) -- fixed-term site identity + weekly date
framework only. Per the explicit instruction that created this file: only the schedule
skeleton (date, week number, an empty materials placeholder) is generated here. No lesson
content, assignment, scripture, or publication scope is invented -- JEONJU_WEEKS[i]["material"]
stays None until a real curriculum is supplied by the user; the renderer must display that as an
explicit "not yet set" state, never a fabricated placeholder sentence.
"""
import datetime

JEONJU_START = datetime.date(2026, 10, 3)
JEONJU_END = datetime.date(2027, 2, 20)

JEONJU_PRELIMINARY_DATE = "2026-10-03"
JEONJU_COURSE_START_DATE = "2026-10-10"
# Last possible class opportunity. With weekly classes from 2026-10-10 that is 20 opportunities; the four
# cancellations below leave exactly 16 instructional sessions ending on 2027-02-20 (the 16th class is the graduation ceremony).
JEONJU_COURSE_END_DATE = JEONJU_END.isoformat()
JEONJU_INTERVAL_DAYS = 7

import jeonju_mwb_data
JEONJU_MWB_PROGRAMS = jeonju_mwb_data.JEONJU_MWB_PROGRAMS

JEONJU_CANCELLATIONS = [
    {"date": "2026-11-07", "reason": "휴강"},
    {"date": "2026-11-28", "reason": "군산 한국어 순회대회"},
    {"date": "2026-12-05", "reason": "천안 다언어 순회대회"},
    {"date": "2027-02-13", "reason": "왕국전도학교"},
]
# (A rescheduling whose newDate equals its date only adds the note to the card: 2027-02-20 graduation ceremony.)
# One-off moves of a class to another day, shown on the session card ("2026/11/15 - 5주 (...)"). The schedule
# engine still counts the class on its weekly slot (`date`); only the shown date and the note change. D1 has no
# field for this, so it is site data layered over the static or live configuration (note: all 12 UI languages).
JEONJU_RESCHEDULES = [
    {"date": "2026-11-14", "newDate": "2026-11-15", "note": {
         "ko": "토요일 본부 대표자 특별 방문 집회로 인해 일요일 오후 2시",
         "vi": "Chủ Nhật lúc 2 giờ chiều vì buổi nhóm họp đặc biệt nhân chuyến thăm của đại diện trụ sở trung ương vào thứ Bảy",
         "cs": "V neděli ve 14:00 kvůli sobotnímu zvláštnímu shromáždění při návštěvě zástupce ústředí",
         "zh_cn": "因星期六有总部代表特别探访聚会，改为星期日下午2点",
         "zh": "因星期六有總部代表特別探訪聚會，改為星期日下午2點",
         "en": "Sunday at 2:00 p.m. due to the special meeting for the headquarters representative’s visit on Saturday",
         "fr": "Dimanche à 14 h en raison de la réunion spéciale pour la visite d’un représentant du siège mondial le samedi",
         "de": "Sonntag um 14 Uhr wegen der besonderen Zusammenkunft zum Besuch eines Vertreters der Weltzentrale am Samstag",
         "hu": "Vasárnap 14 órakor a központi képviselő látogatása alkalmából tartott szombati különleges összejövetel miatt",
         "id": "Hari Minggu pukul 14.00 karena ada perhimpunan istimewa kunjungan wakil kantor pusat pada hari Sabtu",
         "ja": "土曜日の本部代表者の特別訪問の集会のため、日曜日午後2時",
         "pl": "W niedzielę o 14:00 z powodu sobotniego specjalnego zebrania z okazji wizyty przedstawiciela Biura Światowego",
     }},
     {"date": "2027-02-20", "newDate": "2027-02-20", "note": {
         "ko": "졸업식 · 오후 3시 · 전주 서신 왕국회관 2층",
         "vi": "Lễ tốt nghiệp, 3 giờ chiều, tầng 2 Phòng Nước Trời Seosin (Jeonju)",
         "cs": "Slavnostní ukončení kurzu v 15:00, 2. patro Sálu Království Seosin (Jeonju)",
         "zh_cn": "毕业典礼，下午3点，全州西新王国聚会所2楼",
         "zh": "畢業典禮，下午3點，全州西新王國聚會所2樓",
         "en": "Graduation ceremony, 3:00 p.m., 2nd floor of the Seosin Kingdom Hall in Jeonju",
         "fr": "Cérémonie de fin de cours à 15 h, 2e étage de la Salle du Royaume de Seosin (Jeonju)",
         "de": "Abschlussfeier um 15 Uhr, 2. Stock des Königreichssaals Seosin (Jeonju)",
         "hu": "Ballagás 15 órakor, a jeonjui Szeosin Királyság-terem 2. emelete",
         "id": "Wisuda pukul 15.00, lantai 2 Balai Kerajaan Seosin, Jeonju",
         "ja": "卒業式、午後3時、全州・書新の王国会館2階",
         "pl": "Zakończenie kursu o 15:00, 2. piętro Sali Królestwa Seosin w Jeonju",
     }},
]

JEONJU_INFO = {
    "name": "전주 베트남어 학습반",
    "nameEn": "Jeonju Vietnamese Class",
    "startDate": JEONJU_START.isoformat(),
    "endDate": JEONJU_END.isoformat(),
    "schedule": "매주 토요일",
    "kind": "fixed-term",
}

def _build_weeks():
    weeks = []
    cur = JEONJU_START
    week_num = 1
    while cur <= JEONJU_END:
        weeks.append({
            "week": week_num,
            "date": cur.isoformat(),
            "weekday": "Saturday",
            "material": None,  # intentionally unset -- see module docstring
        })
        cur += datetime.timedelta(days=7)
        week_num += 1
    return weeks

JEONJU_WEEKS = _build_weeks()

# Members' Korean name, Vietnamese name and Vietnamese form of address, shown in the [과정] welcome card
# (supplied by the user as a table). The Vietnamese name and the form of address each have a listen button.
JEONJU_CLASS_ROSTER = [
    {"title": {"ko": "2026–2027 전주 베트남어 학습반 성원", "vi": "Thành viên lớp học tiếng Việt Jeonju năm 2026–2027"},
     "members": [
         ["김동주", "Minh Phước", "anh Phước"], ["김영임", "Minh Thương", "chị Thương"], ["김재윤", "Thành Tín", "anh Tín"],
         ["오호경", "Hồ Khánh", "chị Khánh"], ["김종배", "Pháp", "anh Pháp"], ["최미순", "Mỹ Xuân", "chị Xuân"],
         ["박정환", "Hiếu", "anh Hiếu"], ["원혜진", "Hiền", "chị Hiền"], ["박유나", "Na", "em Na"],
         ["박철현", "Trung Dũng", "anh Dũng"], ["송제홍", "Lý", "anh Lý"], ["이서희", "Thụy Vy", "chị Vy"],
         ["이수연", "Xuyến", "chị Xuyến"], ["이종명", "Minh", "anh Minh"], ["이주옥", "Ngọc", "chị Ngọc"],
         ["이제희", "Thiên Vui", "em Vui"], ["이제아", "Thiên Nga", "em Nga"], ["최영주", "Ánh Châu", "chị Châu"],
         ["한상현", "Huy", "anh Huy"], ["한도희", "Đạo", "anh Đạo"], ["서주연", "Quyên", "chị Quyên"],
         ["한정우", "Chinh Du", "em Du"], ["유계화", "Hoa", "chị Hoa"],
     ]},
    {"title": {"ko": "전주 베트남어 집단 성원", "vi": "Thành viên nhóm tiếng Việt Jeonju"},
     "members": [
         ["최찬호", "Lam Phong", "anh Phong"], ["이재순", "Mỹ Duyên", "chị Duyên"], ["김한빈", "Dương Bình", "anh Bình"],
         ["김수민", "Ngọc Bích", "chị Bích"], ["김예나", "Trang Thanh", "em Thanh"], ["쩐응옥마이", "Ngọc Mai", "chị Mai"],
         ["김소영", "Mỹ Tâm", "chị Tâm"], ["김종현", "Minh Trường", "anh Trường", {"ko": "오디오/비디오 담당", "vi": "Phụ trách âm thanh/video"}], ["김대훈", "Huấn", "anh Huấn"],
         ["박준우", "Duy", "anh Duy"],
     ]},
    {"title": {"ko": "강사", "vi": "Giảng viên"},
     "members": [["이주복", "Thành Trung", "anh Trung"]]},
]

# Temporary study groups (임시 조편성) for 2026-11-15 and 2026-11-21 classes
JEONJU_TEMP_STUDY_GROUPS = {
    "title": {
        "vi": "Phân nhóm tạm thời ngày 15, 21/11/2026",
        "cs": "Dočasné rozdělení do studijních skupin na 15. a 21. 11. 2026",
        "zh_cn": "2026年11月15日、21日学习班临时分组",
        "zh": "2026年11月15日、21日學習班臨時分組",
        "en": "Temporary Study Groups for Nov 15 & 21, 2026",
        "fr": "Groupes d’étude temporaires pour les 15 et 21 nov. 2026",
        "de": "Vorübergehende Studiengruppen für den 15. und 21. Nov. 2026",
        "hu": "Ideiglenes tanulmányozási csoportbeosztás (2026. nov. 15. és 21.)",
        "id": "Pembagian Kelompok Belajar Sementara 15 & 21 Nov 2026",
        "ja": "2026/11/15・21 クラス臨時グループ分け",
        "ko": "2026/11/15, 21일 학습반 임시 조편성",
        "pl": "Tymczasowy podział na grupy (15 i 21 lis 2026)",
    },
    "groups": [
        {
            "num": 1,
            "name": "Yêu thương",
            "meaning": {
                "vi": "yêu thương",
                "cs": "láska",
                "zh_cn": "爱心",
                "zh": "愛心",
                "en": "love",
                "fr": "amour",
                "de": "Liebe",
                "hu": "szeretet",
                "id": "kasih",
                "ja": "愛",
                "ko": "사랑",
                "pl": "miłość",
            },
            "members": [["Thanh", "김예나"], ["Na", "박유나"], ["Vui", "이제희"], ["Nga", "이제아"]],
        },
        {
            "num": 2,
            "name": "Vui mừng",
            "meaning": {
                "vi": "vui mừng",
                "cs": "radost",
                "zh_cn": "喜乐",
                "zh": "喜樂",
                "en": "joy",
                "fr": "joie",
                "de": "Freude",
                "hu": "öröm",
                "id": "sukacita",
                "ja": "喜び",
                "ko": "기쁨",
                "pl": "radość",
            },
            "members": [["Bình", "김한빈"], ["Tín", "김재윤"], ["Minh", "이종명"], ["Hiếu", "박정환"]],
        },
        {
            "num": 3,
            "name": "Bình an",
            "meaning": {
                "vi": "bình an",
                "cs": "pokoj",
                "zh_cn": "和平",
                "zh": "和平",
                "en": "peace",
                "fr": "paix",
                "de": "Frieden",
                "hu": "béke",
                "id": "kedamaian",
                "ja": "平和",
                "ko": "평화",
                "pl": "pokój",
            },
            "members": [["Bích", "김수민"], ["Thương", "김영임"], ["Hiền", "원혜진"], ["Ngọc", "이주옥"]],
        },
        {
            "num": 4,
            "name": "Kiên nhẫn",
            "meaning": {
                "vi": "kiên nhẫn",
                "cs": "trpělivost",
                "zh_cn": "耐心",
                "zh": "耐心",
                "en": "patience",
                "fr": "patience",
                "de": "Geduld",
                "hu": "türelem",
                "id": "kesabaran",
                "ja": "辛抱強さ",
                "ko": "오래 참음",
                "pl": "cierpliwość",
            },
            "members": [["Duy", "박준우"], ["Dũng", "박철현"], ["Huy", "한상현"], ["Du", "한정우"]],
        },
        {
            "num": 5,
            "name": "Nhân từ",
            "meaning": {
                "vi": "nhân từ",
                "cs": "laskavost",
                "zh_cn": "仁慈",
                "zh": "仁慈",
                "en": "kindness",
                "fr": "bienveillance",
                "de": "Freundlichkeit",
                "hu": "kedvesség",
                "id": "kebaikan hati",
                "ja": "親切",
                "ko": "친절",
                "pl": "życzliwość",
            },
            "members": [["Huấn", "김대훈"], ["Hoa", "유계화"], ["Đạo", "한도희"], ["Quyên", "서주연"]],
        },
        {
            "num": 8,
            "name": "Mềm mại",
            "meaning": {
                "vi": "mềm mại",
                "cs": "mírnost",
                "zh_cn": "温和",
                "zh": "溫和",
                "en": "mildness",
                "fr": "douceur",
                "de": "Milde",
                "hu": "szelídség",
                "id": "kelembutan",
                "ja": "温和",
                "ko": "온화",
                "pl": "łagodność",
            },
            "members": [["Trung", "이주복"], ["Pháp", "김종배"], ["Xuân", "최미순"], ["Lý", "송제홍"]],
        },
        {
            "num": 9,
            "name": "Tự chủ",
            "meaning": {
                "vi": "tự chủ",
                "cs": "sebeovládání",
                "zh_cn": "自制",
                "zh": "自制",
                "en": "self-control",
                "fr": "maîtrise de soi",
                "de": "Selbstbeherrschung",
                "hu": "önuralom",
                "id": "pengendalian diri",
                "ja": "自制",
                "ko": "자제",
                "pl": "panowanie nad sobą",
            },
            "members": [["Tâm", "김소영"], ["Khánh", "오호경"], ["Vy", "이서희"], ["Xuyến", "이수연"], ["Châu", "최영주"]],
        },
    ],
}

# Study groups (조편성), shown under the class roster in the [과정] welcome card. Each group is named after a
# fruit of the spirit (+ humility), with a Vietnamese name (listen button), its Korean meaning, and its members as
# [Vietnamese call name, Korean name]; the first member is the group leader (조장), who helps the others study Vietnamese.
JEONJU_STUDY_GROUPS = {
    "title": {"ko": "학습반 조편성", "vi": "Phân nhóm lớp học"},
    "note": {"ko": "각 조의 조장이 조원들의 베트남어 학습을 도와줄거예요~^^",
             "vi": "Trưởng nhóm sẽ giúp các thành viên trong nhóm học tiếng Việt nhé~^^"},
    "naming": {"ko": "각 조의 이름을 영의 열매의 9가지 주요 특성 + 겸손으로 지어보았어요."},
    "groups": [
        {"name": "Yêu thương", "meaning": {"ko": "사랑"}, "members": [["Thanh", "김예나"], ["Na", "박유나"], ["Vui", "이제희"], ["Nga", "이제아"]]},
        {"name": "Vui mừng", "meaning": {"ko": "기쁨"}, "members": [["Bình", "김한빈"], ["Hiếu", "박정환"], ["Tín", "김재윤"]]},
        {"name": "Bình an", "meaning": {"ko": "평화"}, "members": [["Bích", "김수민"], ["Hiền", "원혜진"], ["Ngọc", "이주옥"]]},
        {"name": "Kiên nhẫn", "meaning": {"ko": "오래 참음"}, "members": [["Duy", "박준우"], ["Huy", "한상현"], ["Dũng", "박철현"]]},
        {"name": "Nhân từ", "meaning": {"ko": "친절"}, "members": [["Huấn", "김대훈"], ["Đạo", "한도희"], ["Phước", "김동주"]]},
        {"name": "Tốt lành", "meaning": {"ko": "선함"}, "members": [["Phong", "최찬호"], ["Minh", "이종명"], ["Pháp", "김종배"]]},
        {"name": "Đức tin", "meaning": {"ko": "믿음"}, "members": [["Duyên", "이재순"], ["Quyên", "서주연"], ["Khánh", "오호경"], ["Xuân", "최미순"]]},
        {"name": "Mềm mại", "meaning": {"ko": "온화"}, "members": [["Trung", "이주복"], ["Lý", "송제홍"], ["Du", "한정우"]]},
        {"name": "Tự chủ", "meaning": {"ko": "자제"}, "members": [["Tâm", "김소영"], ["Châu", "최영주"], ["Vy", "이서희"], ["Xuyến", "이수연"]]},
        {"name": "Khiêm nhường", "meaning": {"ko": "겸손"}, "members": [["Mai", "쩐응옥마이"], ["Thương", "김영임"], ["Hoa", "유계화"]]},
    ],
}


# 강사 면담 (instructor interviews): 15 minutes after the class, in this order of the listed names (one line
# per class). Past dates are removed. No interview on cancelled class days, 2027-01-30, or graduation day (2027-02-20).
_INTERVIEW_FROM = "2026-11-21"
_INTERVIEW_SKIP = {"2026-10-31", "2026-12-26", "2027-01-30", "2027-02-20"}
_INTERVIEW_ORDER = [
    ["이서희"],
    ["유계화", "최영주"],
    ["김재윤", "오호경"],
    ["이수연"],
    ["박정환", "원혜진", "박준우", "박유나"],
    ["박철현", "한상현"],
    ["송제홍"],
    ["김동주", "쩐응옥마이", "김종현", "김영임"],
]


def _interview_dates():
    moved = {r["date"]: r["newDate"] for r in JEONJU_RESCHEDULES}
    cancelled = {c["date"] for c in JEONJU_CANCELLATIONS}
    out, cur = [], JEONJU_START
    while cur <= JEONJU_END:
        iso = cur.isoformat()
        cur += datetime.timedelta(days=JEONJU_INTERVAL_DAYS)
        if iso in cancelled:
            continue
        iso = moved.get(iso, iso)
        if iso >= _INTERVIEW_FROM and iso not in _INTERVIEW_SKIP:
            out.append(iso)
    return out


_INTERVIEW_DATES = _interview_dates()
assert len(_INTERVIEW_DATES) == len(_INTERVIEW_ORDER), (len(_INTERVIEW_DATES), len(_INTERVIEW_ORDER))
JEONJU_INTERVIEWS = {
    "title": {
        "vi": "Gặp riêng giảng viên",
        "cs": "Rozhovory s lektorem",
        "zh_cn": "导师面谈",
        "zh": "導師面談",
        "en": "Instructor interviews",
        "fr": "Entretiens avec l'enseignant",
        "de": "Dozentengespräche",
        "hu": "Oktatói megbeszélések",
        "id": "Wawancara pengajar",
        "ja": "講師面談",
        "ko": "강사 면담",
        "pl": "Rozmowy z wykładowcą",
    },
    "note": {
        "vi": "Mỗi tuần sau buổi học, kéo dài 15 phút. (Không có buổi gặp vào những ngày nghỉ học, ngày 26/12, ngày 30/01 và 20/02.)",
        "cs": "Koná se 15 minut po každé hodině. (Ve dnech volna, 26. prosince, 30. ledna a 20. února se pohovory nekonají.)",
        "zh_cn": "每周课后进行15分钟。（停课日、12月26日、1月30日及2月20日无面谈。）",
        "zh": "每週課後進行15分鐘。（停課日、12月26日、1月30日及2月20日無面談。）",
        "en": "Held for 15 minutes after each class. (No interviews on cancelled class days, December 26, January 30, and February 20.)",
        "fr": "Se déroule pendant 15 minutes après chaque cours. (Pas d'entretiens les jours sans cours, le 26 décembre, le 30 janvier et le 20 février.)",
        "de": "Findet 15 Minuten nach jedem Unterricht statt. (An unterrichtsfreien Tagen, am 26. Dezember, am 30. Januar und am 20. Februar finden keine Gespräche statt.)",
        "hu": "Minden óra után 15 percig tart. (Szünetnapokon, december 26-án, január 30-án és február 20-án nincs beszélgetés.)",
        "id": "Berlangsung selama 15 menit setelah setiap kelas. (Tidak ada wawancara pada hari libur, 26 Desember, 30 Januari, dan 20 Februari.)",
        "ja": "毎週の授業終了後15分間行われます。（休講日、12月26日、1月30日および2月20日には面談はありません。）",
        "ko": "매주 수업을 마치고 15분간 진행합니다. (휴강일, 12월 26일, 1월 30일, 2월 20일에는 면담이 없습니다.)",
        "pl": "Odbywa się przez 15 minut po każdych zajęciach. (W dni wolne od zajęć, 26 grudnia, 30 stycznia oraz 20 lutego rozmowy nie odbywają się.)",
    },
    "slots": [{"date": d, "members": m} for d, m in zip(_INTERVIEW_DATES, _INTERVIEW_ORDER)],
}

# Every class, from the preliminary meeting to graduation, opens and closes with a Vietnamese song and prayer.
# Prayer assignments per class ("prelim" = 2026-10-03, then source week 1-16): [opening, closing], each
# [Korean name, prayer language "ko"/"vi"]. 김한빈 always prays in Vietnamese. 한정우 (unbaptized publisher) is not assigned.
_P = lambda name, lang=None: [name, lang]
JEONJU_PRAYERS = {
    "prelim": [_P("최찬호", "ko"), _P("이주복", "ko")],
    "1": [_P("김동주", "ko"), _P("김종현", "ko")],
    "2": [_P("김재윤", "ko"), _P("김한빈", "vi")],
    "3": [_P("김종배", "ko"), _P("김대훈", "ko")],
    "4": [_P("박정환", "ko"), _P("박준우", "ko")],
    "5": [_P("박철현", "ko"), _P("이주복", "ko")],
    "6": [_P("송제홍", "ko"), _P("김한빈", "vi")],
    "7": [_P("이종명", "ko"), _P("김종현", "ko")],
    "8": [_P("한상현", "ko"), _P("김대훈", "ko")],
    "9": [_P("한도희", "ko"), _P("박준우", "ko")],
    "10": [_P("이주복", "ko"), _P("김한빈", "vi")],
    "11": [_P("김동주", "vi"), _P("김재윤", "vi")],
    "12": [_P("김종배", "vi"), _P("박정환", "vi")],
    "13": [_P("박철현", "vi"), _P("송제홍", "vi")],
    "14": [_P("이종명", "vi"), _P("한상현", "vi")],
    "15": [_P("한도희", "vi"), _P("김동주", "vi")],
    "16": [_P("이주복", "ko"), _P("순회감독자", "ko")],   # the circuit overseer closes the graduation
}

# Opening / closing Vietnamese song of each class (supplied by the user), keyed like JEONJU_PRAYERS.
JEONJU_SONGS = {
    "prelim": ['BÀI HÁT 133 Thờ phượng Đức Giê-hô-va trong thời thanh xuân', 'BÀI HÁT 46 Cảm tạ Cha Giê-hô-va'],
    "1": ['BÀI HÁT 41 Xin nghe lời cầu nguyện của con', 'BÀI HÁT 46 Cảm tạ Cha Giê-hô-va'],
    "2": ['BÀI HÁT 93 Xin Cha ban phước cho buổi nhóm họp', 'BÀI HÁT 17 “Tôi muốn”'],
    "3": ['BÀI HÁT 47 Hãy cầu nguyện với Cha Giê-hô-va hằng ngày', 'BÀI HÁT 5 Các công việc kỳ diệu của Đức Chúa Trời'],
    "4": ['BÀI HÁT 51 Chúng ta dâng mình cho Đức Chúa Trời!', 'BÀI HÁT 100 Hãy bày tỏ lòng hiếu khách'],
    "5": ['BÀI HÁT 135 Đức Giê-hô-va mến gọi: ‘Hỡi con, hãy khôn ngoan!’', 'BÀI HÁT 67 “Hãy rao giảng lời Đức Chúa Trời”'],
    "6": ['BÀI HÁT 54 “Đây là đường”', 'BÀI HÁT 73 Xin giúp chúng con dạn dĩ'],
    "7": ['BÀI HÁT 70 Tìm kiếm những người xứng đáng', 'BÀI HÁT 59 Hãy cùng tôi ngợi khen Đức Giê-hô-va'],
    "8": ['BÀI HÁT 96 Cuốn sách của Đức Chúa Trời—Kho tàng vô giá', 'BÀI HÁT 11 Công trình sáng tạo ngợi khen Đức Chúa Trời'],
    "9": ['BÀI HÁT 41 Xin nghe lời cầu nguyện của con', 'BÀI HÁT 80 “Nếm thử và nghiệm thấy Đức Giê-hô-va tốt thay!”'],
    "10": ['BÀI HÁT 93 Xin Cha ban phước cho buổi nhóm họp', 'BÀI HÁT 17 “Tôi muốn”'],
    "11": ['BÀI HÁT 47 Hãy cầu nguyện với Cha Giê-hô-va hằng ngày', 'BÀI HÁT 5 Các công việc kỳ diệu của Đức Chúa Trời'],
    "12": ['BÀI HÁT 51 Chúng ta dâng mình cho Đức Chúa Trời!', 'BÀI HÁT 100 Hãy bày tỏ lòng hiếu khách'],
    "13": ['BÀI HÁT 135 Đức Giê-hô-va mến gọi: ‘Hỡi con, hãy khôn ngoan!’', 'BÀI HÁT 67 “Hãy rao giảng lời Đức Chúa Trời”'],
    "14": ['BÀI HÁT 54 “Đây là đường”', 'BÀI HÁT 73 Xin giúp chúng con dạn dĩ'],
    "15": ['BÀI HÁT 70 Tìm kiếm những người xứng đáng', 'BÀI HÁT 59 Hãy cùng tôi ngợi khen Đức Giê-hô-va'],
    "16": ['BÀI HÁT 133 Thờ phượng Đức Giê-hô-va trong thời thanh xuân', 'BÀI HÁT 46 Cảm tạ Cha Giê-hô-va'],
}

# Homework for the weeks without class (keyed by the cancelled date): review the named source weeks'
# study items and preview the next class's items, spread over Monday-Friday.
JEONJU_BREAK_ASSIGNMENTS = {
    "2026-11-07": {"review": [1, 2], "preview": 5},
    "2026-11-28": {"review": [1, 2, 3, 4], "preview": 7},
    "2026-12-05": {"review": [5, 6], "preview": 7},
}

# 2026-10-03 is a preliminary meeting without lessons: its study items are taught at the first class (10-10).
# Its homework (10/5-9) stays in the welcome card.
JEONJU_PRELIM_ITEMS_TO_WEEK1 = True

# The last class (2027-02-20) has only these; every other item of that week is done at the class before it.
JEONJU_LAST_WEEK_ONLY = ["파수대 집회 실연 (사회, 낭독, 발표)", "졸업", "베트남어 노래 (46번) 합창"]

# What each 2-hour class can actually cover (class-time simulation, 2026-10): some items are only started in class and
# finished as homework, and a few are homework only. Applied by the page over the static or live curriculum.
# - rules: [regex on the item's Korean text, note key] -> the note shown under the item in the class card.
#   "vocab" is shown only on a vocabulary range of more than 100 words.
# - weeks[source week]: "notes" {item Korean text: note key}; "homeworkOnly" [item Korean text or "일반 문법 a~b번"]:
#   not taught in that class -- previewed in the homework before it and reviewed in the homework after it;
#   "toPrelim": done at the preliminary meeting instead (phone setup).
# - notes: the 12-language note texts.
JEONJU_CLASS_SCOPE = {
    "rules": [
        ["^일반 문법 ", "grammar"],
        ["^이웃 사람과의 대화 ", "neighbor"],
        ["^(행누 \\d+과:|행누:|랑제 )", "reading"],
        ["^베트남어 어휘 학습 ", "vocab"],
    ],
    "weeks": {
        "1": {"toPrelim": ["베트남어 발음 설정"]},
        "7": {"notes": {"베트남어로 일기쓰고 발표": "groups"}, "homeworkOnly": ["문장 생성기로 문장 만들기 연습"]},
        "11": {"homeworkOnly": ["제공 연설 1,2,3,4 복습"]},
        "15": {"homeworkOnly": ["일반 문법 197~209번", "이웃 사람과의 대화 11번", "베트남어 B1/B2 문형 16~20 (A–Z 문법 사전)",
                                "문화 17번", "일상 생활 문장 180~190번", "제공 연설 전체 복습"]},
    },
    "notes": {
        "grammar": {"ko": "수업: 핵심 문형 3~4개 · 나머지는 과제", "en": "In class: 3–4 key patterns · the rest is homework",
                    "vi": "Trên lớp: 3–4 mẫu câu chính · phần còn lại là bài tập", "ja": "授業：重要文型3～4個・残りは宿題",
                    "zh": "課堂：3～4個重點句型・其餘為作業", "zh_cn": "课堂：3～4个重点句型・其余为作业",
                    "cs": "Na hodině: 3–4 hlavní vzorce · zbytek za domácí úkol", "de": "Im Unterricht: 3–4 Kernmuster · der Rest als Hausaufgabe",
                    "fr": "En classe : 3 ou 4 structures clés · le reste en devoir", "hu": "Órán: 3–4 fő minta · a többi házi feladat",
                    "id": "Di kelas: 3–4 pola utama · sisanya PR", "pl": "Na zajęciach: 3–4 główne wzorce · reszta jako zadanie domowe"},
        "neighbor": {"ko": "수업: 앞부분만 역할 읽기 · 전체는 과제", "en": "In class: role-read the first part · the whole dialogue is homework",
                     "vi": "Trên lớp: đọc phân vai phần đầu · cả bài là bài tập", "ja": "授業：前半だけ役割読み・全体は宿題",
                     "zh": "課堂：只分角色朗讀前半・全文為作業", "zh_cn": "课堂：只分角色朗读前半・全文为作业",
                     "cs": "Na hodině: čtení první části po rolích · celý rozhovor za úkol",
                     "de": "Im Unterricht: ersten Teil mit verteilten Rollen lesen · das Ganze als Hausaufgabe",
                     "fr": "En classe : lecture à rôles du début · le dialogue entier en devoir", "hu": "Órán: az eleje szerepek szerint · az egész házi feladat",
                     "id": "Di kelas: baca berperan bagian awal · seluruh dialog PR", "pl": "Na zajęciach: początek z podziałem na role · całość jako zadanie domowe"},
        "reading": {"ko": "수업: 한 단락만 함께 읽기 · 나머지는 과제", "en": "In class: read one paragraph together · the rest is homework",
                    "vi": "Trên lớp: cùng đọc một đoạn · phần còn lại là bài tập", "ja": "授業：1段落だけ一緒に読む・残りは宿題",
                    "zh": "課堂：只一起讀一段・其餘為作業", "zh_cn": "课堂：只一起读一段・其余为作业",
                    "cs": "Na hodině: společně jeden odstavec · zbytek za úkol", "de": "Im Unterricht: einen Absatz gemeinsam lesen · der Rest als Hausaufgabe",
                    "fr": "En classe : un paragraphe lu ensemble · le reste en devoir", "hu": "Órán: egy bekezdés közösen · a többi házi feladat",
                    "id": "Di kelas: baca satu paragraf bersama · sisanya PR", "pl": "Na zajęciach: jeden akapit wspólnie · reszta jako zadanie domowe"},
        "vocab": {"ko": "수업: 약 100개만 확인 · 나머지는 매일 어휘 과제", "en": "In class: about 100 words · the rest in the daily vocabulary homework",
                  "vi": "Trên lớp: khoảng 100 từ · phần còn lại trong bài tập từ vựng hằng ngày", "ja": "授業：約100語だけ確認・残りは毎日の語彙の宿題",
                  "zh": "課堂：只確認約100個・其餘在每日詞彙作業", "zh_cn": "课堂：只确认约100个・其余在每日词汇作业",
                  "cs": "Na hodině: asi 100 slov · zbytek v denním úkolu ze slovíček", "de": "Im Unterricht: etwa 100 Wörter · der Rest in der täglichen Vokabelaufgabe",
                  "fr": "En classe : une centaine de mots · le reste dans le devoir quotidien de vocabulaire", "hu": "Órán: kb. 100 szó · a többi a napi szókincsfeladatban",
                  "id": "Di kelas: sekitar 100 kata · sisanya di PR kosakata harian", "pl": "Na zajęciach: około 100 słów · reszta w codziennym zadaniu ze słownictwa"},
        "groups": {"ko": "수업: 조별 발표", "en": "In class: presentations in small groups", "vi": "Trên lớp: trình bày theo nhóm",
                   "ja": "授業：グループ別発表", "zh": "課堂：分組發表", "zh_cn": "课堂：分组发表", "cs": "Na hodině: prezentace ve skupinách",
                   "de": "Im Unterricht: Vorträge in Kleingruppen", "fr": "En classe : présentations par petits groupes",
                   "hu": "Órán: bemutatás kiscsoportokban", "id": "Di kelas: presentasi per kelompok", "pl": "Na zajęciach: prezentacje w grupach"},
    },
}
_LANGS12 = {"ko", "vi", "en", "ja", "zh", "zh_cn", "cs", "de", "fr", "hu", "id", "pl"}
assert all(set(t) == _LANGS12 and all(t.values()) for t in JEONJU_CLASS_SCOPE["notes"].values())
assert all(k in JEONJU_CLASS_SCOPE["notes"] for _, k in JEONJU_CLASS_SCOPE["rules"])

# A task added to every weekday of the weekly homework for a run of weeks: "from" = the Monday of the first homework
# week, "weeks" = how many consecutive homework weeks, "kind" = "preview" / "review".
# 베트남어 일기 쓰기: the 12-12 class (7주) brings three weeks of diary (준비물: 3주간 쓴 일기), so 11/23-27,
# 11/30-12/4 and 12/7-11 practise it every day.
JEONJU_DAILY_TASKS = [
    {"from": "2026-11-23", "weeks": 3, "kind": "preview",
     "text": {"ko": "베트남어 일기 쓰기", "vi": "Viết nhật ký bằng tiếng Việt", "en": "Write a diary in Vietnamese",
              "ja": "ベトナム語で日記を書く", "zh": "用越南語寫日記", "zh_cn": "用越南语写日记",
              "cs": "Psaní deníku ve vietnamštině", "de": "Tagebuch auf Vietnamesisch schreiben",
              "fr": "Écrire son journal en vietnamien", "hu": "Naplóírás vietnamiul",
              "id": "Menulis buku harian dalam bahasa Vietnam", "pl": "Pisanie pamiętnika po wietnamsku"}},
]
assert all(set(t["text"]) == _LANGS12 and all(t["text"].values()) for t in JEONJU_DAILY_TASKS)

# Regional editing boundary: [교과] / [16주 과정] overrides
# When None, build_app.py inherits the shared JW CURR_WEEKS, CURR_WELCOME, CURR_PHASES, CURR_ASSIGNMENTS.
JEONJU_CURR_WELCOME = None
JEONJU_CURR_PHASES = None
JEONJU_CURR_WEEKS = None
JEONJU_CURR_ASSIGNMENTS = None


# [대화] > [문화]: jw.org articles listed at the bottom (JEONJU). Each article by its jw.org docid (shown with the finder share link of the
# learner's language; every language jw.org has it in -- all 12 here, checked 2026-10-12) and its title in each language.
JEONJU_CULTURE_JW_ARTICLES = [
    {"docid": "101999365", "titles": {"vi": "Tham quan Vịnh Hạ Long ở Việt Nam", "ko": "베트남의 ‘용이 내려온 만’을 찾아가다", "en": "Visiting Vietnam’s Bay of the Descending Dragon", "ja": "ベトナムの下竜湾を訪ねる", "zh": "暢遊越南的下龍灣", "zh_cn": "畅游越南的下龙湾", "de": "Ein Besuch in Vietnams Bucht des herabsteigenden Drachen", "fr": "Viêt Nam : excursion au “ lieu de la descente du Dragon ”", "pl": "Wycieczka do wietnamskiej Zatoki Zstępującego Smoka", "cs": "Navštívili jsme vietnamský záliv Snášejícího se draka", "hu": "Meglátogatjuk a vietnami Leszálló Sárkány öblét", "id": "Mengunjungi Teluk Ha Long di Vietnam"}},
    {"docid": "102005764", "titles": {"vi": "Cuộc chiến làm thay đổi đời tôi", "ko": "내 삶을 바꾸어 놓은 전쟁", "en": "A Conflict That Changed My Life", "ja": "戦争に行って私の人生は変わった", "zh": "一場戰爭改變了我的一生", "zh_cn": "一场战争改变了我的一生", "de": "Ein Krieg, der mein Leben veränderte", "fr": "Un conflit qui a changé ma vie", "pl": "Konflikt, który zmienił moje życie", "cs": "Válka, která změnila můj život", "hu": "Egy háború, amely megváltoztatta az életem", "id": "Konflik yang Mengubah Kehidupan Saya"}},
    {"docid": "102006409", "titles": {"vi": "Dòng sông vĩ đại Mekong", "ko": "메콩 강—그 장대한 물줄기를 따라", "en": "Meet the Mighty Mekong", "ja": "大河メコンの恵み", "zh": "壯麗的湄公河", "zh_cn": "壮丽的湄公河", "de": "Eindrücke vom mächtigen Mekong", "fr": "Le généreux Mékong", "pl": "Potężny Mekong", "cs": "Majestátní řeka Mekong", "hu": "Látogass el a hatalmas Mekonghoz!", "id": "Inilah Dia, si Perkasa Mekong"}},
    {"docid": "102001771", "titles": {"vi": "Thú lạ của Việt Nam", "ko": "베트남의 숨겨져 있던 동물들", "en": "Vietnam’s Hidden Animals", "ja": "ベトナムの知られざる動物たち", "zh": "鮮為人知的動物", "zh_cn": "鲜为人知的动物", "de": "Vietnams verborgene Tiere", "fr": "La mystérieuse faune du Viêt Nam", "pl": "Nieznane zwierzęta Wietnamu", "cs": "Dosud neznámá vietnamská zvířata", "hu": "Vietnam ismeretlen állatai", "id": "Satwa Vietnam yang Belum Dikenal"}},
    {"docid": "2015361", "titles": {"vi": "Nhớ về tình yêu thương lúc ban đầu đã giúp tôi chịu đựng", "ko": "처음 사랑을 기억하며 인내해 온 삶", "en": "Remembering My First Love Has Helped Me to Endure", "ja": "最初の愛を忘れないことが力になりました", "zh": "牢記最初為什麼會愛耶和華", "zh_cn": "牢记最初为什么会爱耶和华", "de": "Ich habe meine erste Liebe bewahrt", "fr": "Me rappeler mon amour du début m’aide à endurer", "pl": "Pamiętanie o mojej pierwszej miłości pomaga mi trwać", "cs": "Stále si připomínám svou první lásku k Jehovovi", "hu": "Segített kitartani, hogy megőriztem az első szeretetemet", "id": "Bertekun Karena Ingat Kasih kepada Yehuwa"}},
]
