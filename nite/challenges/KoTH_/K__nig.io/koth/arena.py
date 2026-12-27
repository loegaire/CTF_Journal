"""Local model of the published game rules, using recorded opponent moves.

This is a strategy comparison, not the authoritative server. Opponents follow
their recorded paths and cannot react to a changed board. Payloads are omitted.
"""
import argparse
import collections
import json
import pathlib
import random

N = 28
SPAWNS = [(4, 4), (23, 4), (4, 23), (23, 23)]


def transform(point, seat):
    x, y = point
    return (27-x if seat & 1 else x, 27-y if seat & 2 else y)


def frames(events):
    players = {p['id']: (p['x'], p['y']) for p in events[0]['players']}
    order = list(players)
    result = [[players[p] for p in order]]
    for e in events[1:]:
        if e['type'] != 'tick_update':
            continue
        for p in e['players']:
            players[p['id']] = (p['x'], p['y'])
        for p in e['removed_player_ids']:
            players[p] = None
        result.append([players[p] for p in order])
    result += [result[-1]] * (281-len(result))
    return result


class Game:
    def __init__(self, seed=0):
        self.land = [-1] * (N*N)
        self.tail = [-1] * (N*N)
        self.pos = list(SPAWNS)
        self.infected = [False]*4
        self.alive = [True]*4
        self.scores = [0]*4
        self.counts = [9]*4
        self.rng = random.Random(seed)
        self.tick = 0
        self.pids = [0,1,2,3]
        self.control = [0]*4
        self.captures = []
        for p, (x, y) in enumerate(SPAWNS):
            for yy in range(y-1,y+2):
                for xx in range(x-1,x+2):
                    self.land[yy*N+xx] = p

    def infect(self, p):
        self.infected[p] = True
        self.tail = [-1 if t == p else t for t in self.tail]

    def capture(self, p):
        if p not in self.tail:
            return
        for i, owner in enumerate(self.tail):
            if owner == p:
                self.land[i] = p
                self.tail[i] = -1
        # Flood can pass through wall cells: a wall cannot close an enclosure.
        seen = set()
        queue = collections.deque()
        for y in range(N):
            for x in range(N):
                if x in (0,N-1) or y in (0,N-1):
                    i=y*N+x
                    seen.add(i)
                    queue.append(i)
        while queue:
            i=queue.popleft()
            x,y=i%N,i//N
            for j in ((i-1 if x else -1),(i+1 if x<N-1 else -1),
                      (i-N if y else -1),(i+N if y<N-1 else -1)):
                if j>=0 and j not in seen and self.land[j]!=p:
                    seen.add(j)
                    queue.append(j)
        for i in range(N*N):
            if i not in seen:
                self.land[i]=p
        self.counts=[self.land.count(q) for q in range(4)]
        self.captures.append((self.tick,p,self.counts[p]))
        for q in range(4):
            if self.alive[q] and self.counts[q]==0:
                self.alive[q]=False
                self.scores[p]+=1500
                self.tail=[-1 if t==q else t for t in self.tail]

    def move(self, p, new):
        if not self.alive[p] or new==self.pos[p]:
            return
        if new is None:
            self.alive[p]=False
            return
        x,y=new
        if x<1 or x>26 or y<1 or y>26:
            self.alive[p]=False
            return
        self.pos[p]=new
        i=y*N+x
        for q in range(4):
            if q!=p and self.alive[q] and self.pos[q]==new:
                self.infect(p)
                self.infect(q)
        t=self.tail[i]
        if t>=0:
            self.infect(t)
        owner=self.land[i]
        if owner>=0 and owner!=p and not self.infected[owner]:
            self.infect(p)
        if owner==p:
            if self.infected[p]:
                self.infected[p]=False
            else:
                self.capture(p)
        elif not self.infected[p]:
            self.tail[i]=p

    def step(self, moves):
        self.tick+=1
        order=list(range(4)); self.rng.shuffle(order)
        for p in order:
            self.move(p,moves[p])
        self.counts=[self.land.count(q) for q in range(4)]
        for p in range(4):
            if self.alive[p]:
                self.scores[p]+=self.counts[p]
            self.control[p]=self.control[p]+1 if self.alive[p] and self.counts[p]>=338 else 0
        winner=next((p for p in range(4) if self.control[p]>=20),None)
        live=[p for p in range(4) if self.alive[p]]
        if len(live)==1:
            winner=live[0]
        if winner is not None or self.tick==280:
            for p in live:
                self.scores[p]+=(280-self.tick)*self.counts[p]
            if winner is not None:
                self.scores[winner]+=1000
            else:
                best=max(self.scores)
                top=[p for p in range(4) if self.scores[p]==best]
                if len(top)==1:self.scores[top[0]]+=1000
            best=max(self.scores)
            top=[p for p in range(4) if self.scores[p]==best]
            for p in top:self.scores[p]+=1500//len(top)
            return True
        return False


class Route:
    def __init__(self, points, seat):
        self.points=[transform(p,seat) for p in points]
        self.index=0

    def next(self, pos):
        while self.index<len(self.points) and pos==self.points[self.index]:
            self.index+=1
        if self.index==len(self.points):
            return pos
        x,y=pos; tx,ty=self.points[self.index]
        return (x+(1 if tx>x else -1),y) if x!=tx else (x,y+(1 if ty>y else -1))


def route(a=16,b=16,style=0):
    if style==4:
        # Close the central part first, then add the outer strip in 20 moves.
        points=[(5,4),(5,5),(a,5),(a,b),(1,b),(1,4),(3,4),
                (1,4),(1,1),(a,1),(a,4)]
        points += [(a,1),(26,1),(26,b),(a,b),(a,1)]
        points += [(1,1),(1,26),(a,26),(a,b),(1,b),(1,1)]
        return points
    if style==0:
        points=[(4,3),(a,3),(a,b),(3,b),(3,3)]
    elif style==1:
        points=[(3,4),(3,b),(a,b),(a,3),(3,3)]
    elif style==2:
        points=[(4,1),(1,1),(1,b),(a,b),(a,1),(5,1),(5,3)]
    else:
        points=[(5,4),(5,5),(a,5),(a,b),(1,b),(1,4),(3,4)]
    points += [(3,1),(1,1),(1,b),(a,b),(a,1),(3,1)]
    # Try both adjoining flanks, returning home after each circuit.
    points += [(a,1),(26,1),(26,b),(a,b),(a,1)]
    points += [(1,1),(1,26),(a,26),(a,b),(1,b),(1,1)]
    return points


def run(trace,points,seat,seed=0):
    g=Game(seed); bot=Route(points,seat)
    for tick in range(1,281):
        moves=list(trace[tick]); moves[seat]=bot.next(g.pos[seat])
        if g.step(moves):break
    return g


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--search',action='store_true');args=ap.parse_args()
    traces=[frames(json.loads(p.read_text())) for p in pathlib.Path('replays').glob('*.json')]
    if args.search:
        results=[]
        for style in range(4):
            for a in range(12,20):
                for b in range(12,20):
                    scores=[]; wins=0
                    for trace in traces:
                        for seat in range(4):
                            g=run(trace,route(a,b,style),seat)
                            scores.append(g.scores[seat]);wins+=g.scores[seat]==max(g.scores)
                    results.append(dict(a=a,b=b,style=style,mean=sum(scores)/len(scores),worst=min(scores),wins=wins))
        results.sort(key=lambda r:(r['wins'],r['mean']),reverse=True)
        pathlib.Path('search_results.json').write_text(json.dumps(results,indent=2)+'\n')
        print(json.dumps(results[:12],indent=2))
    else:
        for ti,trace in enumerate(traces):
            for seat in range(4):
                g=run(trace,route(),seat)
                print(ti,seat,g.scores,g.captures)


if __name__=='__main__':main()
