"""Fixed-node exploratory screen. Uses the repository match harness, not the 64-game ladder."""
import sys, json, time, pathlib, multiprocessing
import chess, chess.engine
sys.path.insert(0,str(pathlib.Path("prunex/tools/stockfish-2.0-match").resolve()))
from run_match import play_one, opening_board, OPENINGS, sha256
ROOT=pathlib.Path.cwd()
NODES=15000
OPENING_INDICES=(0,1,2,5)
def run(label):
    path=ROOT/label/"prunex"
    sf=ROOT/"stockfish/src/stockfish"
    out=ROOT/("screen-"+label); out.mkdir(exist_ok=True)
    wins=draws=losses=0; start=time.monotonic()
    with chess.engine.SimpleEngine.popen_uci(str(path),timeout=60) as pr, chess.engine.SimpleEngine.popen_uci(str(sf),timeout=60) as opp, (out/"games.pgn").open("w") as pgn,(out/"games.jsonl").open("w") as js:
        opp.configure({"Hash":64,"Threads":1})
        for i,oi in enumerate(OPENING_INDICES):
            name,san=OPENINGS[oi]
            for j,color in enumerate((chess.WHITE,chess.BLACK)):
                game,record=play_one(pr,opp,opening_board(san),color,NODES,2*i+j+1,1,name)
                game.headers["Event"]="Exploratory 8-game screen";game.headers["PrunexVariant"]=label
                print(game,file=pgn,end="\n\n",flush=True)
                print(json.dumps(record),file=js,flush=True)
                if record["result"]=="1/2-1/2": draws+=1
                elif record["result"]==("1-0" if color else "0-1"): wins+=1
                else: losses+=1
                print(label,i+1,record["prunex_color"],record["result"],record["termination"],flush=True)
    summary=dict(variant=label,nodes=NODES,opening_indices=OPENING_INDICES,wins=wins,draws=draws,losses=losses,points=wins+draws/2,games=8,score=(wins+draws/2)/8,prunex_sha256=sha256(path),stockfish_sha256=sha256(sf),stockfish_hash_mb=64,prunex_tt_bits=20,threads=1,elapsed_s=round(time.monotonic()-start,2),scope="Exploratory small paired screen, not the formal 64-game ladder or an Elo estimate.")
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(summary,flush=True)
if __name__=="__main__":
    with multiprocessing.Pool(2) as pool: pool.map(run,["baseline","candidate"])
