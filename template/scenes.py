"""Choreography template: one block per question. Executed by scripts/render.py inside scripts/pyqwb.py, so all
helpers and constants are in scope (see the docstring of scripts/pyqwb.py and docs/LAYOUT.md).

Rules that make it look like a teacher solving the real book, not a slideshow:
  * every timing comes from a spoken word: wt(scene, 'word'). Run `render.py <prj> times` to see the words.
  * LEFT = the red-marker hand ('R'): highlight the stem while it is read, X each trap on the word that names it,
    band + ring + tick the answer, ring the key strip.
  * RIGHT = the black-marker hand ('B'): draw the explanation live (pic / stroke / label), ONE red accent per
    question (the key arrow, the trick line), blue for a second label colour only if needed.
  * book-crop coordinates are measured in pixels on book/qNN.png (open it in any viewer and read x, y).
Copy QBLOCK below for every question; delete what a question does not need.
"""

# ================================================================ INTRO (scene 0)
sh = qspan('intro')
hdr = Card('hdr', 40, 120, 860, st(0) + .05, sh)                     # book/hdr.png = the paper's header strip
label(CFG['board_title'], BX0 + 445, 110, st(0) + .3, sh, size=96, role='title', center=True, dur=1.1)
label(CFG['paper'], BX0 + 200, 700, st(0) + 2.0, sh, size=80, role='caption', color=RED, dur=.9)
label(f"{CFG['total_questions']} questions · A to Z", BX0 + 200, 805, st(0) + 3.0, sh, size=56, dur=1.1)


# ================================================================ QBLOCK: Q01
def question_01():
    q = qspan('01'); i0 = qscenes('01')[0]                           # i0 = this question's first scene
    counter('01', q)
    card = Card('q01', 40, 200, 860, st(i0) + .05, q)                # book/q01.png = stem + options crop
    key = Card('key', 40, 940, 760, st(i0) + .4, q)                  # book/key.png = answer-key strip of that page
    swipe(card, 90, 8, 650, 58, wt(i0, 'Question') + .6, wt(i0, 'Question') + 2.5, q)   # highlighter reads the stem
    label('Q1 · <topic>', BX0, 95, st(i0) + .5, q, size=60, role='title', dur=1.0)
    # --- explanation on the board (scene i0 + 1): draw what the VO says, on its words
    # pic('drawing', BX0 + 60, 260, wt(i0 + 1, 'word'), wt(i0 + 1, 'word2', end=True), q, scale=.5)
    # stroke([(BX0 + 100, 600), (BX0 + 400, 600)], wt(i0 + 1, 'word'), .5, q, color=RED, width=8, arrow=True)
    # --- tick moment (scene i0 + 2): answer + traps on the book
    # answer(card, (140, 198, 1010, 298), (112, 222), (38, 240), wt(i0 + 2, 'answer'), q, key=key, key_xy=(245, 52))
    # trap(card, 115, 100, wt(i0 + 2, 'Y', exact=True), q)
    # --- trick (scene i0 + 3), the red accent of this question
    # label('TRICK:', BX0, 900, wt(i0 + 3, 'Trick'), q, size=48, role='caption', dur=.5)
    # label('<desi line>', BX0 + 190, 900, wt(i0 + 3, 'yaad') + .3, q, size=50, role='caption', color=RED, dur=1.3)


question_01()

# ================================================================ OUTRO + end card (no tool / AI credit, ever)
o = qspan('outro'); io = qscenes('outro')[-1]
end_card(voend(io) - .8, o)
