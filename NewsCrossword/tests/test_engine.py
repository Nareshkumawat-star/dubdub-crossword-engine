import copy,json,random,subprocess,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from engine import *
from starter.check_puzzle import check
from verify_run import read
SAMPLE=json.loads((BASE/"starter/sample_puzzle.json").read_text(encoding="utf-8"))
def fixtures():
    out=[]
    for w in SAMPLE["words"]:
        src=w["source"]
        a=Article(src["title"],src["url"],src["published_date"],w["topic"],src["title"]+". "+w["answer"]+" is the highlighted term.")
        out.append(a)
    return out
class EngineTests(unittest.TestCase):
    def test_demo_hints_follow_crossings(self):
        demo=subprocess.run([sys.executable,BASE/"demo.py",BASE/"starter/sample_puzzle.json"],
                            input="hint 1d\n3A ALBUM\nhint 1D\nquit\n",
                            stdout=subprocess.PIPE,encoding="utf-8",check=True)
        before,after=demo.stdout.split("Correct!")
        self.assertIn("A = Across (left to right)",before)
        self.assertIn("D = Down (top to bottom)",before)
        self.assertIn("Start at row 1, column 1",before)
        self.assertIn("Known letters  _ _ _ _ _ _ _",before)
        self.assertIn("Known letters  _ _ A _ _ _ _",after)
        self.assertNotIn("TRAILER",demo.stdout)
        self.assertIn("Score: 1/8",after)

    def test_utf8_puzzle_round_trip(self):
        puzzle=copy.deepcopy(SAMPLE)
        clue="Who said “India’s prize is ₹500”?"
        puzzle["words"][0]["clue"]=clue
        with TemporaryDirectory() as folder:
            path=Path(folder)/"puzzle.json"
            dump(path,puzzle)
            self.assertEqual(read(path),puzzle)
            self.assertIn(clue.encode("utf-8"),path.read_bytes())
            demo=subprocess.run([sys.executable,BASE/"demo.py",path],input="quit\n",
                                stdout=subprocess.PIPE,encoding="utf-8",check=True)
            self.assertIn(clue,demo.stdout)
    def test_original_checker(self): self.assertEqual(check(SAMPLE),[])
    def test_grid_generation(self):
        cs=[Candidate(w["answer"],w["clue"],a,1) for w,a in zip(SAMPLE["words"],fixtures())]
        grid,words_=layout(cs,{t:1 for t in TOPICS},random.Random(27),500000)
        p=dict(SAMPLE,grid=grid,words=words_,plays=[])
        p["plays"]=[play(p,x,fixtures(),choose=lambda v:{"word":v["clues"][0]["id"],"guess":""}) for x in LIMIT]
        self.assertEqual(check(p),[])
        self.assertEqual(len(words_),8)
    def test_player_view_no_answer_key(self):
        p=copy.deepcopy(SAMPLE); view=player_view(p,"sports_fan",fixtures(),{},set())
        self.assertTrue(all("answer" not in clue and "source" not in clue for clue in view["clues"]))
        self.assertTrue(all(set(r)<={"_","#"} for r in view["grid"]))
        for a in view["news"]: self.assertEqual(bool(a["text"]),a["topic"]=="sports")
    def test_all_persona_limits(self):
        for who,limit in LIMIT.items():
            result=play(SAMPLE,who,fixtures(),choose=lambda v:{"word":v["clues"][0]["id"],"guess":""})
            self.assertTrue(result["gave_up"]);self.assertEqual(len(result["attempts"]),limit);self.assertEqual(result["words_solved"],0)
    def test_crossings_after_correct(self):
        captured=[]
        def choose(view):
            clue=view["clues"][0];captured.append(view)
            return {"word":clue["id"],"guess":next(w["answer"] for w in SAMPLE["words"] if w["id"]==clue["id"])}
        res=play(SAMPLE,"sports_fan",fixtures(),choose=choose)
        self.assertEqual(res["words_solved"],8)
        self.assertTrue(any(ch.isalpha() for row in captured[1]["grid"] for ch in row))
        self.assertEqual(len({a["word"] for a in res["attempts"]}),8)
    def test_invalid_repeated_guesses(self):
        res=play(SAMPLE,"sports_fan",fixtures(),choose=lambda v:{"word":"bogus","guess":"TRAILER"})
        self.assertEqual(res["words_solved"],0);self.assertTrue(res["gave_up"])
        self.assertEqual(len({a["word"] for a in res["attempts"]}),3)
    def test_update_is_from_observed_scores(self):
        levels={t:1 for t in TOPICS};p=copy.deepcopy(SAMPLE)
        p["plays"]=[play(p,x,fixtures(),choose=lambda v:{"word":v["clues"][0]["id"],"guess":""}) for x in LIMIT]
        log=adapt(levels,p); self.assertTrue(any(v<1 for v in levels.values()))
        self.assertEqual(log["scores"],{x:0 for x in LIMIT}); self.assertEqual(log["before"],{t:1 for t in TOPICS})
    def test_source_and_clue_validation(self):
        a=fixtures()[0]
        self.assertIsNone(valid_candidate(a,"FAKE","Not found",1))
        self.assertIsNone(valid_candidate(a,"TRAILER","The trailer",1))
    def test_disjoint_dates(self):
        with self.assertRaises(ValueError): run([Path("2026-12-25.json")]*5,[],Path("output"),27)
if __name__=="__main__": unittest.main()
