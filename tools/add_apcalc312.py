#!/usr/bin/env python3
"""
Appends AP Precalculus Topic 3.12 (Equivalent Representations of Trig Functions)
cards to the cards_master tab of the Math Flashcards spreadsheet.
"""

import json
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials

SPREADSHEET_ID = "11SzrA-74qZgYW9JXpe7LMXb8bDqxSQmL05X6VLYeLcA"
CREDENTIALS_FILE = "/Users/mrmath3/Documents/GitHub/Math-Flashcards/tools/credentials.json"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

DECK = "AP Precalculus AB"
UNIT = "3.12"
CARD_TYPE = "cloze"
NEEDS_IMAGE = "FALSE"
TAGS = "apcalc unit3.12 trig-identities precalc"
SUSPENDED = "FALSE"
NOTES = ""
Q_FORMAT = "math"
A_FORMAT = "math"
D_FORMAT = "math"

# All 26 cards: (id, question, answer, d1, d2, d3)
CARDS = [
    # Pythagorean identities
    ("apc312_01", r"\sin^2(\theta) + \cos^2(\theta)",
     r"1",
     r"\sin(\theta) + \cos(\theta)", r"1 + \sin^2(\theta)", r"\cos^2(\theta) - \sin^2(\theta)"),

    ("apc312_02", r"1",
     r"\sin^2(\theta) + \cos^2(\theta)",
     r"\sin(\theta) + \cos(\theta)", r"\sin^2(\theta) + \cos(\theta)", r"\cos^2(\theta) + \sin(\theta)"),

    ("apc312_03", r"1 + \tan^2(\theta)",
     r"\sec^2(\theta)",
     r"\csc^2(\theta)", r"\csc(\theta)", r"\sec(\theta)"),

    ("apc312_04", r"\sec^2(\theta)",
     r"1 + \tan^2(\theta)",
     r"1 - \tan^2(\theta)", r"1 + \cot^2(\theta)", r"1 - \cot^2(\theta)"),

    ("apc312_05", r"1 + \cot^2(\theta)",
     r"\csc^2(\theta)",
     r"\sec^2(\theta)", r"\csc(\theta)", r"\sec(\theta)"),

    ("apc312_06", r"\csc^2(\theta)",
     r"1 + \cot^2(\theta)",
     r"1 + \tan^2(\theta)", r"1 + \csc^2(\theta)", r"1 + \sin^2(\theta)"),

    # Cofunction / inverse trig identities
    ("apc312_07", r"\cos^{-1}(x)",
     r"\sin^{-1}\left(\sqrt{1 - x^2}\right)",
     r"\cos^{-1}\left(\sqrt{1 - x^2}\right)", r"\sin^{-1}(x)", r"\cos^{-1}(x^2)"),

    ("apc312_08", r"\sin^{-1}\left(\sqrt{1 - x^2}\right)",
     r"\cos^{-1}(x)",
     r"\sin^{-1}(x)", r"\sin^{-1}(1 - x^2)", r"\cos^{-1}\left(\sqrt{1 - x^2}\right)"),

    ("apc312_09", r"\sin^{-1}(x)",
     r"\cos^{-1}\left(\sqrt{1 - x^2}\right)",
     r"\cos^{-1}(x)", r"\cos^{-1}(1 - x^2)", r"\sin^{-1}\left(\sqrt{1 - x^2}\right)"),

    ("apc312_10", r"\cos^{-1}\left(\sqrt{1 - x^2}\right)",
     r"\sin^{-1}(x)",
     r"\cos^{-1}(x)", r"\cos^{-1}(x^2)", r"\sin^{-1}(1 - x^2)"),

    # Sum / difference identities — sin
    ("apc312_11", r"\sin(a + b)",
     r"\sin(a)\cos(b) + \cos(a)\sin(b)",
     r"\sin(a)\cos(b) - \cos(a)\sin(b)", r"\sin(a)\sin(b) - \cos(a)\cos(b)", r"\sin(a)\sin(b) + \cos(a)\cos(b)"),

    ("apc312_12", r"\sin(a)\cos(b) + \cos(a)\sin(b)",
     r"\sin(a + b)",
     r"\cos(a + b)", r"\sin(a - b)", r"\cos(a - b)"),

    ("apc312_13", r"\sin(a - b)",
     r"\sin(a)\cos(b) - \cos(a)\sin(b)",
     r"\sin(a)\cos(b) + \cos(a)\sin(b)", r"\cos(a)\sin(b) - \sin(a)\cos(b)", r"\sin(a)\sin(b) - \cos(a)\cos(b)"),

    ("apc312_14", r"\sin(a)\cos(b) - \cos(a)\sin(b)",
     r"\sin(a - b)",
     r"\cos(a - b)", r"\sin(a + b)", r"\cos(a + b)"),

    # Sum / difference identities — cos
    ("apc312_15", r"\cos(a + b)",
     r"\cos(a)\cos(b) - \sin(a)\sin(b)",
     r"\cos(a)\cos(b) + \sin(a)\sin(b)", r"\sin(a)\sin(b) - \cos(a)\cos(b)", r"\cos(a)\sin(b) + \sin(a)\cos(b)"),

    ("apc312_16", r"\cos(a)\cos(b) - \sin(a)\sin(b)",
     r"\cos(a + b)",
     r"\sin(a + b)", r"\cos(a - b)", r"\sin(a - b)"),

    ("apc312_17", r"\cos(a - b)",
     r"\cos(a)\cos(b) + \sin(a)\sin(b)",
     r"\cos(a)\cos(b) - \sin(a)\sin(b)", r"\cos(a)\sin(b) + \sin(a)\cos(b)", r"\cos(a)\sin(b) - \sin(a)\cos(b)"),

    ("apc312_18", r"\cos(a)\cos(b) + \sin(a)\sin(b)",
     r"\cos(a - b)",
     r"\sin(a - b)", r"\cos(a + b)", r"\sin(a + b)"),

    # Double angle — sin
    ("apc312_19", r"\sin(2\theta)",
     r"2\sin(\theta)\cos(\theta)",
     r"\sin(\theta)\cos(\theta)", r"2\sin(\theta) - \cos(\theta)", r"2\sin(\theta) - 1"),

    ("apc312_20", r"2\sin(\theta)\cos(\theta)",
     r"\sin(2\theta)",
     r"\cos(2\theta)", r"\cos(\theta)\sin(\theta)", r"\sin^2(\theta) + \cos^2(\theta)"),

    # Double angle — cos (three equivalent forms, each as its own forward+reverse pair)
    ("apc312_21", r"\cos(2\theta)",
     r"\cos^2(\theta) - \sin^2(\theta)",
     r"\cos^2(\theta) + \sin^2(\theta)", r"\sin^2(\theta) - \cos^2(\theta)", r"1 - \cos^2(\theta)"),

    ("apc312_22", r"\cos^2(\theta) - \sin^2(\theta)",
     r"\cos(2\theta)",
     r"\sin(2\theta)", r"1", r"1 - \sin^2(\theta)"),

    ("apc312_23", r"\cos(2\theta)",
     r"2\cos^2(\theta) - 1",
     r"2\cos(\theta) - 1", r"\cos^2(\theta) - 2", r"1 - 2\cos^2(\theta)"),

    ("apc312_24", r"2\cos^2(\theta) - 1",
     r"\cos(2\theta)",
     r"\sin^2(\theta)", r"\sin(2\theta)", r"2\sin^2(\theta)"),

    ("apc312_25", r"\cos(2\theta)",
     r"1 - 2\sin^2(\theta)",
     r"1 - \sin^2(\theta)", r"2\sin^2(\theta) - 1", r"1 - 2\cos^2(\theta)"),

    ("apc312_26", r"1 - 2\sin^2(\theta)",
     r"\cos(2\theta)",
     r"\cos^2(\theta)", r"2\cos^2(\theta)", r"\sin(2\theta)"),
]


def main():
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    service = build("sheets", "v4", credentials=creds)
    sheet = service.spreadsheets()

    rows = []
    for card_id, q, a, d1, d2, d3 in CARDS:
        rows.append([
            card_id, DECK, UNIT, q, a, d1, d2, d3,
            CARD_TYPE, NEEDS_IMAGE, TAGS, SUSPENDED, NOTES,
            Q_FORMAT, A_FORMAT, D_FORMAT
        ])

    body = {"values": rows}
    result = sheet.values().append(
        spreadsheetId=SPREADSHEET_ID,
        range="cards_master!A:P",
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body=body
    ).execute()

    updated = result.get("updates", {}).get("updatedRows", 0)
    print(f"✅ Appended {updated} rows to cards_master.")


if __name__ == "__main__":
    main()
