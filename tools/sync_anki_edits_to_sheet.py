"""
sync_anki_edits_to_sheet.py

Syncs edits made directly in Anki back to the cards_master Google Sheet.
Applies the 20 substantive changes found by comparing the Anki txt export
against the sheet-generated content for the AP Calculus AB deck.

Changes by group:
  GROUP 1: + C added to indefinite integral answers (6 cards)
  GROUP 2: +\dots added to Riemann sum answers (4 cards)
  GROUP 3: Label lines added via <br> appended to answers (4 cards)
  GROUP 4: Wording tweaks to questions/answers (3 cards)
  GROUP 5: LaTeX \text{} formatting fixes in questions (2 cards)
"""

import gspread
from google.oauth2.service_account import Credentials

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
CREDS_FILE = '/Users/mrmath3/Documents/GitHub/Math-Flashcards/tools/credentials.json'
SHEET_KEY = '11SzrA-74qZgYW9JXpe7LMXb8bDqxSQmL05X6VLYeLcA'

# All edits are applied to cards_master.
# Structure: { 'card_id': { 'field': 'new_value', ... }, ... }
# Fields: 'question' (col D), 'answer' (col E)

EDITS = {

    # ── GROUP 1: + C added to indefinite integral answers ──────────────────
    # These cards previously omitted + C; you added it directly in Anki.
    # a_format is 'text' for APC-043/046, 'math' for the rest.
    # We update the answer column (E) to match.

    'APC-043': {
        'answer': 'add one, divide down + C',
    },
    'APC-045': {
        # Also fixed the blank \, to x
        'answer': '\\ln| x |+C',
    },
    'APC-046': {
        'answer': 'stays the same + C',
    },
    'APC-047': {
        'answer': '-\\cos+C',
    },
    'APC-048': {
        'answer': '\\sin+C',
    },
    'APC-049': {
        'answer': '\\tan+C',
    },

    # ── GROUP 2: +\dots appended to Riemann sum answers ────────────────────
    # Riemann sums show only the first two terms; \dots signals continuation.

    'APC-084': {
        'answer': '(b - a) \\cdot f(a) + (c - b) \\cdot f(b)+\\dots',
    },
    'APC-085': {
        'answer': '(b - a) \\cdot f(b) + (c - b) \\cdot f(c)+\\dots',
    },
    'APC-086': {
        'answer': '(c - a) \\cdot f(b)+\\dots',
    },
    'APC-087': {
        'answer': '(b - a) \\cdot \\text{avg}[f(a)\\ \\&\\ f(b)] + (c - b) \\cdot \\text{avg}[f(b)\\ \\&\\ f(c)]+\\dots',
    },

    # ── GROUP 3: Label lines appended to answers via <br> ──────────────────
    # The anki tab formula wraps math answers in \(...\), so we need to append
    # the <br> label INSIDE the answer field so it flows through the formula.
    # The formula is: \( + answer + \) so the label must be AFTER the closing \)
    # BUT — since the anki tab formula just wraps the answer, and these cards
    # have a_format='math', the formula produces \(ANSWER\).
    # The label text is appended after the \) in Anki directly.
    # We need to store it in the answer field such that the formula output matches.
    # Solution: store the full desired back content in the answer field and
    # change a_format to 'text' so the formula outputs it verbatim.
    # However, that would break the LaTeX rendering for the math part.
    # Better approach: the answer field stores ONLY the math content,
    # and the <br> label is appended in the anki tab via a helper formula.
    # Since we don't have that infrastructure yet, we'll store the combined
    # string in the answer field and set a_format to 'text'.
    # The LaTeX will render because the \(...\) is already in the string.

    'APC-007': {
        # Continuity Test back
        'answer': '\\(\\lim_{x \\to a^-} f(x) = \\lim_{x \\to a^+} f(x) = f(a)\\)<br>&nbsp; &nbsp; &nbsp;left&nbsp; &nbsp; &nbsp; =&nbsp; &nbsp; &nbsp;right&nbsp; &nbsp; &nbsp;= height',
        'a_format': 'text',   # changed so formula outputs verbatim
    },
    'APC-012': {
        # MVT formula back
        'answer': "\\(f'(c) = \\frac{f(b) - f(a)}{b - a}\\)<br>Tangent slope = Average slope",
        'a_format': 'text',
    },
    'APC-020': {
        # Differentiability Test back
        'answer': "\\(\\lim_{x \\to a^-} f'(x) = \\lim_{x \\to a^+} f'(x) = f'(a)\\)<br>&nbsp;left slope&nbsp; = right slope = tangent slope",
        'a_format': 'text',
    },
    'APC-033': {
        # tangent line equation back
        'answer': "\\(y - \\square = \\square(x - \\square)\\)<br>&nbsp; &nbsp; &nbsp;f(x)&nbsp; &nbsp;f'(x)&nbsp; &nbsp; &nbsp; x",
        'a_format': 'text',
    },

    # ── GROUP 4: Wording tweaks ─────────────────────────────────────────────

    'APC-059': {
        # particular solution — added "(optional: isolate)"
        'answer': 'separate, integrate, evaluate, (optional: isolate)',
    },
    'APC-079': {
        # "final amount:" → "final (end) amount:"
        'question': 'final (end) amount:',
    },
    'APC-080': {
        # added "equation" to clarify
        'question': 'Given a (+) rate and (−) rate equation:',
    },

    # ── GROUP 5: LaTeX \text{} formatting fixes ─────────────────────────────
    # These fronts had plain text mixed into math mode without \text{}.
    # Anki fixed them to use proper \text{} wrappers.

    'APC-083': {
        'question': '\\text{What does} \\int_a^b f\'(x)\\,dx \\text{ mean?}',
    },
    'APC-088': {
        'question': '\\text{What does }\\frac{1}{b-a} \\int_a^b f\'(x)\\,dx\\text{ mean?}',
    },
}


def get_card_row_map(ws):
    """Return dict of {card_id: row_number (1-indexed)} from cards_master."""
    all_vals = ws.get_all_values()
    header = all_vals[0]
    id_col = header.index('id')
    row_map = {}
    for i, row in enumerate(all_vals[1:], start=2):  # row 2 = first data row
        if row and row[id_col]:
            row_map[row[id_col]] = i
    return row_map, header


def col_letter(header, field_name):
    """Return A-based column letter for a field name."""
    idx = header.index(field_name)  # 0-based
    return chr(ord('A') + idx)


def main():
    gc = gspread.service_account(filename=CREDS_FILE)
    sh = gc.open_by_key(SHEET_KEY)
    ws = sh.worksheet('cards_master')

    row_map, header = get_card_row_map(ws)

    # Map field names to column names in the sheet
    field_to_col = {
        'question': 'question',   # col D
        'answer':   'answer',     # col E
        'a_format': 'a_format',   # col O
        'q_format': 'q_format',   # col N
    }

    updates = []   # list of (A1 notation, value)

    for card_id, changes in EDITS.items():
        if card_id not in row_map:
            print(f"WARNING: {card_id} not found in sheet — skipping")
            continue
        row = row_map[card_id]
        for field, new_val in changes.items():
            col_name = field_to_col[field]
            col_idx = header.index(col_name)
            col_letter_str = chr(ord('A') + col_idx)
            cell = f"{col_letter_str}{row}"
            updates.append((cell, new_val))
            print(f"  {card_id} {field}: {cell} → {repr(new_val)}")

    print(f"\nApplying {len(updates)} cell updates...")

    # Batch update using raw value input (no formula interpretation)
    data = [{'range': cell, 'values': [[val]]} for cell, val in updates]
    ws.batch_update(data, value_input_option='RAW')

    print("Done! All edits applied to cards_master.")
    print("\nNote: Cards APC-007, APC-012, APC-020, APC-033 had their a_format")
    print("changed from 'math' to 'text' so the full combined string (LaTeX + label)")
    print("passes through the anki tab formula verbatim.")


if __name__ == '__main__':
    main()
