import sys
sys.path.insert(0, "/home/thinh/.local/lib/python3.14/site-packages")
import chess
fen="2r3k1/5ppp/8/8/8/8/5PPP/6K1 b"
b=chess.Board(fen)
print(b)
print("turn", "black" if b.turn==chess.BLACK else "white")
print("legal:", [(m.uci(), b.san(m)) for m in b.legal_moves])
print("is_check:", b.is_check())
# Piece values and engine-like static eval (black perspective: positive = good for black)
vals={chess.PAWN:100, chess.KNIGHT:320, chess.BISHOP:330, chess.ROOK:500, chess.QUEEN:900, chess.KING:0}
def eval_board(board):
    # material + pawn advancement, from side-to-move perspective? return from black's perspective
    s=0
    for sq,p in board.piece_map().items():
        v=vals[p.piece_type]
        if p.color==chess.BLACK: s+=v
        else: s-=v
    return s
# negamax
def negamax(board, depth, alpha=-10**9, beta=10**9):
    if board.is_checkmate():
        return -100000 - depth if board.turn==chess.WHITE else 100000 + depth
    if board.is_stalemate() or board.is_insufficient_material() or board.is_repetition(2):
        return 0
    if depth==0:
        # eval from side to move perspective
        e=eval_board(board)
        return e if board.turn==chess.BLACK else -e
    best=-10**9
    for m in sorted(board.legal_moves, key=lambda m: 0):
        board.push(m)
        sc=-negamax(board, depth-1, -beta, -alpha)
        board.pop()
        if sc>best: best=sc
        if best>alpha: alpha=best
        if alpha>=beta: break
    return best
moves=[]
for m in b.legal_moves:
    b.push(m)
    sc=-negamax(b, 4)
    b.pop()
    moves.append((sc, m.uci(), b.san(m)))
moves.sort(reverse=True)
for sc,uci,san in moves[:10]:
    print(sc, uci, san)
