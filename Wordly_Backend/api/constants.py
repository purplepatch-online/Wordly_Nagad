# api/constants.py

from decouple import config

DOMAIN = config("DOMAIN", default="https://newbackend.quizard.live")
QUIZARD_DOMAIN = config("QUIZARD_DOMAIN", default="https://www.quizard.live/")
WORDLY_DOMAIN = config("WORDLY_DOMAIN", default="https://wordly.quizard.live")


SERVICE_TYPES = [
        "Daily", "Tournament", "Bcs", "Sports",
        "Wordly", "SpellingBee", "MemoryMatch",
        "SudokuEasy", "SudokuMedium", "SudokuHard", "SudokuExpert"
    ]

SUB_TOPIC_CATEGORY_ID_LIST = {
    "bcs_prep": [1, 4, 7, 8, 9, 24, 28, 32],

    "bcs_job": [25, 1, 4, 6, 7, 8, 9, 24, 25, 28, 32, 33],

    "bcs_class8": [9, 28, 29, 32, 33, 43, 38, 34],

    # "sports_fifa": [37, 45],
    # "sports_cricket": [2, 3],
    # "sports_sports": [2, 3],
}

SUB_TOPIC_CONFIG = {
    149: [
        {"label": "BCS প্রস্তুতি", "value": "bcs_prep"},
        {"label": "জব প্রিপারেশন", "value": "bcs_job"},
        {"label": "৮ম শ্রেণি বৃত্তি প্রস্তুতি", "value": "bcs_class8"},
    ],

    # 75: [
    #     {"label": "ফিফা", "value": "sports_fifa"},
    #     # {"label": "ক্রিকেট সিরিজ", "value": "sports_cricket"},
    #     {"label": "স্পোর্টস কুইজ", "value": "sports_sports"},
    # ],
}

# SUB_TOPIC_CONFIG = {
#     149: (
#         ("bcs_prep", "BCS প্রস্তুতি"),
#         ("bcs_job", "জব প্রিপারেশন"),
#         ("bcs_class8", "৮ম শ্রেণি বৃত্তি প্রস্তুতি"),
#     ),
#     75: (
#         ("sports_football", "ফুটবল বিশ্বকাপ"),
#         ("sports_cricket", "ক্রিকেট সিরিজ"),
#         ("sports_all", "সব খেলাধুলা"),
#     ),
# }

GLOBAL_EVENT_SERVICE_MAP = {
    "Daily": {
        "event_id": 34,
        "is_merge": False,
        "is_game": False,
        "is_quiz": True
    },
    "Tournament": {
        "event_id": 150,
        "is_merge": False,
        "is_game": False,
        "is_quiz": True
    },
    "Wordly": {
        "event_ids": {
            "Bangla": 67,
            "English": 79
        },
        "is_merge": True,
        "is_game": False,
        "is_quiz": True
    },
    "BCS": {
        "event_id": 149,
        "is_merge": False,
        "is_game": False,
        "is_quiz": True
    },
    "Sports": {
        "event_id": 75,
        "is_merge": False,
        "is_game": False,
        "is_quiz": True
    },
    "SpellingBee": {
        "event_id": 134,
        "is_merge": False,
        "is_game": False,
        "is_quiz": True
    },
    "MemoryMatch": {
        "event_id": 151,
        "is_merge": False,
        "is_game": True,
        "is_quiz": False,
        "difficulties": ["easy", "medium", "hard"]
    }
}

SUDOKU_EVENTS = [152, 153, 154, 155]

def get_all_event_list():
    event_list = [34, 75, 149, 150, 134, 67, 79, 151]
    return event_list

def get_event_list():
    event_list = [34, 75, 149, 150, 134]
    return event_list

def get_wordly_event_list():
    event_list = [67, 79]
    return event_list

def get_winner_event_list():
    event_list = [34, 75, 149, 150, 134, 67]
    return event_list

def get_game_winner_event_list():
    event_list = [151]
    return event_list

def get_wordly_winner_event():
    event_id = 67
    return event_id

def get_game_winner_event():
    event_id = 151
    return event_id

def get_difficulties():
    difficulties = ['easy', 'medium', 'hard']
    return difficulties




# PORTALS
BKASH_QUIZARD_PORTAL = 15
BKASH_WORDLY_PORTAL = 18
BKASH_QUIZARD_APPINAPP_PORTAL = 20
ROBI_QUIZARD_PORTAL = 21
ROBI_WORDLY_PORTAL = 22

ROBI_PORTALS = (ROBI_QUIZARD_PORTAL, ROBI_WORDLY_PORTAL)

PORTAL_CONFIG_MAPPING = {
    20: 15,
    21: 15,
    22: 18
}

PORTAL_CONFIG = {
    BKASH_QUIZARD_PORTAL: {
        "name": "Bkash Quizard",
        "operator": "bkash",
        "service": "quiz",
        "is_appinapp": False,
        "company_id": 15,
        "parent_company_id": 15
    },
    BKASH_WORDLY_PORTAL: {
        "name": "Bkash Wordly",
        "operator": "bkash",
        "service": "wordly",
        "is_appinapp": False,
        "company_id": 18,
        "parent_company_id": 18
    },
    BKASH_QUIZARD_APPINAPP_PORTAL: {
        "name": "Bkash Quizard AppInApp",
        "operator": "bkash",
        "service": "quiz",
        "is_appinapp": True,
        "company_id": 20,
        "parent_company_id": 15 # mapped to bkash quiz company
    },
    ROBI_QUIZARD_PORTAL: {
        "name": "Robi Quizard",
        "operator": "robi",
        "service": "quiz",
        "is_appinapp": False,
        "company_id": 21,
        "parent_company_id": 15 # mapped to bkash quiz company
    },
    ROBI_WORDLY_PORTAL: {
        "name": "Robi Wordly",
        "operator": "robi",
        "service": "wordly",
        "is_appinapp": False,
        "company_id": 22,
        "parent_company_id": 18  # mapped to bkash quiz company
    }
}


