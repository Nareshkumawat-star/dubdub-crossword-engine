"""Playable CLI preview of a generated news crossword. No model or key needed."""
import argparse,json,sys
from pathlib import Path
from shutil import get_terminal_size
from textwrap import fill
from engine import cell_locations

def known_letters(word, revealed):
    return " ".join(revealed.get(cell, "_") for cell in cell_locations(word))

def show_hint(word, revealed):
    direction = "left to right" if word["direction"] == "across" else "top to bottom"
    topic = word["topic"].replace("_", " ").title()
    print(f'\n{word["id"]}  |  {topic}  |  {len(word["answer"])} letters')
    print(f'Start at row {word["row"]}, column {word["col"]}. Read {direction}.')
    print("Known letters ", known_letters(word, revealed))
    print(word["clue"])

def show(puzzle,revealed,solved):
    starts={(w["row"]-1,w["col"]-1):w["id"][:-1] for w in puzzle["words"]}
    print("\n    "+" ".join(f"{i:>4}" for i in range(1,10)))
    for r,row in enumerate(puzzle["grid"]):
        cells=[]
        for c,ch in enumerate(row):
            marker=starts.get((r,c),"")
            shown="#" if ch=="#" else revealed.get((r,c),"_")
            cells.append(f"{marker:>2}{shown:>2}")
        print(f"{r+1:>2}  "+" ".join(cells))
    remaining = [w for w in puzzle["words"] if w["id"] not in solved]
    if not remaining:
        return
    print("\nHINTS   A = Across (left to right)    D = Down (top to bottom)")
    print("        Numbers mark word starts.    # = blocked    _ = missing letter")
    width = max(len("Known letters"), max(len(known_letters(w, revealed)) for w in remaining))
    columns = get_terminal_size().columns if sys.stdout.isatty() else None
    print(f'\n ID  Direction  Length  {"Known letters":<{width}}  Clue')
    for w in remaining:
        prefix = (f'{w["id"]:>3}  {w["direction"].title():<9}  {len(w["answer"]):^6}  '
                  f'{known_letters(w, revealed):<{width}}  ')
        if columns:
            print(fill(w["clue"], width=columns, initial_indent=prefix,
                       subsequent_indent=" " * len(prefix) if columns >= 80 else "    "))
        else:
            print(prefix + w["clue"])
    example = remaining[0]["id"]
    print(f"\nEnter a clue ID and your guess (e.g. {example} WORD), hint {example}, or quit.")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("puzzle",type=Path);args=ap.parse_args()
    p=json.loads(args.puzzle.read_text(encoding="utf-8")); ws={w["id"]:w for w in p["words"]}
    revealed={}; solved=set()
    print("NEWS CROSSWORD",p["news_date"])
    show(p,revealed,solved)
    while len(solved)<8:
        try: command=input("> ").strip()
        except EOFError: break
        if command.lower()=="quit":break
        parts=command.split(maxsplit=1)
        if parts and parts[0].lower()=="hint":
            ident = parts[1].upper() if len(parts)==2 else next(i for i in ws if i not in solved)
            if ident not in ws:
                print("Choose a clue ID from the board.")
            elif ident in solved:
                print("Already solved.")
            else:
                show_hint(ws[ident],revealed)
            continue
        if len(parts)!=2 or parts[0].upper() not in ws:
            print("Use a clue ID followed by your guess.");continue
        ident,answer=parts[0].upper(),parts[1].strip().upper()
        if ident in solved: print("Already solved.");continue
        w=ws[ident]
        if answer!=w["answer"]:print("Not quite. Try another.");continue
        solved.add(ident);revealed.update(zip(cell_locations(w),answer));print("Correct!")
        show(p,revealed,solved)
    print(f"Score: {len(solved)}/8")
    if len(solved)==8:
        print("News sources:")
        for w in p["words"]:print(w["id"],w["source"]["title"],w["source"]["url"])
if __name__=="__main__":
    # Windows can default to a legacy code page when output is redirected.
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    main()
