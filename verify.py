"""Finite models for The cost of preserving initial segment complexity.

No network or third-party modules.  Run with Python 3.10+.
This is not a formal verification of the computability arguments.
"""
from fractions import Fraction as F
from itertools import product, permutations
from collections import defaultdict
from random import Random
from math import factorial


def check(a):
    if not a:
        raise AssertionError("a finite inequality or invariant failed")


def prefixes(w):
    return tuple(w[:j] for j in range(len(w)+1))


def words(h):
    return tuple(format(i, '0%db' % h) for i in range(2**h)) if h else ('',)


def minimum(pairs):
    """Minimum root mass for a specified choice of an entry per request."""
    demand = defaultdict(F)
    for v,t in pairs:
        demand[v] = max(demand[v], t)
    if not pairs:
        return F(0)
    # Process the ancestor closure from the bottom up.  This computation
    # is independent of the recursion used in the strategy.
    levels = {w for v,t in pairs for w in prefixes(v)}
    for w in sorted(levels, key=len, reverse=True):
        demand[w] = max(demand[w], demand[w+'0']+demand[w+'1'])
    return demand['']


def feasible(lists,budget):
    """Search over all choices for the transcript, including a final wait."""
    for choices in product(*lists):
        if minimum(choices) <= budget:
            return True
    return False


def game(v,b,levels):
    """Yield the next list.  The reply is the chosen index on that list."""
    if not levels:
        return
    (d,w), *rest = levels
    k = sum((a for i,a in rest), F(0))/2
    r = v + '0'*(d-1-len(v))
    check(len(r) == d-1)
    gate = (r+'0', b)
    if w >= 2*k:
        answer = yield (gate,)
        check(answer == 0)
        return
    e = w*b/(2*k)
    trial = game(r+'00',e,rest)
    reply = None
    while True:
        try:
            options = trial.send(reply)
        except StopIteration:
            yield from game(r+'01',b,rest)
            return
        reply = yield options+(gate,)
        if reply == len(options):
            yield from game(r+'1',b-e,rest)
            return


def check_game(levels):
    """Replay every possible history, including immediate and late switches."""
    budgets = dict(levels)
    b = F(7,11)
    required = b*sum(budgets.values())/2
    todo = [()]
    complete = waits = 0
    while todo:
        history = todo.pop()
        g = game('',b,levels)
        asked,paid = [],[]
        try:
            choices = next(g)
            for a in history:
                asked.append(choices)
                u,t = choices[a]
                paid.append((u,budgets[len(u)]*t))
                choices = g.send(a)
        except StopIteration:
            check(len(asked)==len(history))
            check(minimum(paid) >= required)
            check(feasible(asked,b))
            complete += 1
        else:
            longest = max((v for v,t in choices),key=len)
            check(all(longest.startswith(v) and t>0 for v,t in choices))
            check(feasible(asked+[choices],b))
            waits += 1
            todo.extend(history+(a,) for a in range(len(choices)))
    return complete,waits


def unequal_games():
    examples = [(F(1),)*4, (F(3,7),F(5,9),F(4,3),F(2,7))]
    for length in range(1,4):
        examples.extend(product((F(1,5),F(1,2),F(1),F(3,2),F(5)),repeat=length))
    ends = waits = 0
    for x in examples:
        u,v = check_game(tuple(zip((1,3,6,10),x)))
        ends += u
        waits += v
    print('Weighted levels:',len(examples),'schedules,',ends,'completed histories,',
          waits,'possible waiting positions')


def counts():
    # Each row orders *all* the lengths available before a round.  The
    # last length in the row is the one saved for an offline assignment.
    def explore(S,used,marks):
        if not S:
            check(max(marks) == len(marks))
            check(sorted(used)==list(range(len(marks))))
            return 1
        total=0
        for order in permutations(S):
            chosen=order[-1]
            check(all(chosen in order[j:] for j in range(len(order))))
            nmarks=tuple(m+int(i in order) for i,m in enumerate(marks))
            total += explore(S-{chosen}, used+(chosen,),nmarks)
        return total
    t=0
    for n in range(1,6):
        total=explore(set(range(n)),(),(0,)*n)
        wanted=1
        for j in range(1,n+1):
            wanted*=factorial(j)
        check(total==wanted)
        t += total
    for k in range(1,17):
        n=2**k
        check(sum(2**i for i in range(k))==n-1)
        check((2*n-1)<2**(k+1))
    print('Conditional lists:',t,'orders of deletions across all rounds for 1 to 5 lengths')


def semis(nodes,rand):
    # Normalized, with some of the mass stopped at interior nodes.
    stops=rand.choices(nodes, k=12)
    a=defaultdict(F)
    for v in stops:
        for u in prefixes(v):
            a[u]+=F(1,12)
    return a


def stopped(rand):
    nodes = [w for j in range(5) for w in words(j)]
    events=full=nonconvex=0
    for _ in range(225):
        r={w:F(rand.randrange(1,19),2**(3+len(w))) for w in nodes}
        ms=[semis(nodes,rand) for i in range(6)]
        weights=[rand.randint(1,5) for m in ms]
        weights=[F(n,sum(weights)) for n in weights]
        t=F(rand.randint(1,9),2)
        eta=F(rand.randrange(1,8),8)
        hit={v:{i for i,m in enumerate(ms)
                 if any(m[u]>t*r[u] for u in prefixes(v))} for v in nodes}
        pick=[v for v in nodes if sum(weights[i] for i in hit[v])>eta]
        rand.shuffle(pick)
        q=defaultdict(F)
        stops={}
        for v in pick:
            delta=min(r[u]-q[u] for u in prefixes(v))
            check(delta>=0)
            stops[v]=delta
            for u in prefixes(v): q[u]+=delta
            check(any(q[u]==r[u] for u in prefixes(v)))
            full+=1
        for v in nodes:
            check(q[v]<=r[v])
            if len(v)<4 and r[v]>r[v+'0']+r[v+'1']: nonconvex+=1
        cost=F(0)
        for i,m in enumerate(ms):
            roots=[v for v in nodes if i in hit[v] and
                   (not v or i not in hit[v[:-1]])]
            paid=sum(stops[v] for v in pick if i in hit[v])
            check(paid==sum(q[u] for u in roots))
            check(paid<=sum(r[u] for u in roots)<=F(1)/t)
            cost+=paid*weights[i]
            events+=1
        check(eta*q['']<=cost<=F(1)/t)
    print('Stopped mass:',events,'first-crossing identities,',full,
          'admitted words,',nonconvex,'strict failures of the child capacity inequality')


def upper(rand):
    nodes=[w for j in range(1,6) for w in words(j)]
    rounds=charges=0
    for _ in range(175):
        mu=[semis(nodes,rand) for i in range(4)]
        h=[F(0)]+[F(rand.randrange(1,10),10) for i in range(5)]
        q=defaultdict(F)
        bill=[defaultdict(F) for m in mu]
        for v in rand.sample(nodes,len(nodes)):
            path=prefixes(v)[1:]
            gaps=[max((h[len(u)]*m[u]-q[u],u) for u in path) for m in mu]
            delta=min(vv for vv,u in gaps)
            if delta<=0: continue
            for u in prefixes(v):q[u]+=delta
            for i,(gap,u) in enumerate(gaps):
                bill[i][u]+=delta
                check(bill[i][u]<=mu[i][u]*h[len(u)])
                charges+=1
        for v in words(5):
            check(any(all(h[len(u)]*m[u]<=q[u] for u in prefixes(v)[1:]) for m in mu))
            rounds+=1
        check(q['']<=sum(h))
        check(all(sum(b.values())==q[''] for b in bill))
    print('Upper allocation:',rounds,'branches with a common admissible oracle,',
          charges,'individual charges')



def run_inside(game, extra):
    """Offer extra choices until interrupted, then reissue the pending request."""
    active = True
    a = None
    while True:
        try:
            q = game.send(a)
        except StopIteration as end:
            return (end.value, not active)
        if active:
            a = yield q + extra
            if a not in extra:
                continue
            active = False
        a = yield q


def cells(start, width, mesh, budget):
    """Widths and costs in units of the finest mesh."""
    left = list(budget)
    x = start
    while x < start + width:
        i = next(i for i,b in enumerate(left) if b)
        v = mesh[i]
        check(x % v == 0 and x+v <= start+width)
        option = (i,x,v)
        if sum(left[i+1:]) >= v:
            seed = [0]*(i+1)+left[i+1:]
            cost,interrupted = yield from run_inside(cells(x,v,mesh,seed),(option,))
            if interrupted:
                left = [b-w for b,w in zip(left,cost)]
            else:
                yield (option,)
                left[i] -= v
        else:
            yield (option,)
            left[i] -= v
        check(min(left) >= 0)
        x += v
    return [b-w for b,w in zip(budget,left)]


def packet(start,width,mesh,i=0):
    """Two meshes per player pair. Output a common vector of time charges."""
    t = [0]*len(mesh)
    if i == len(mesh):
        return t
    a,b = mesh[i]
    check(width%a == 0 and a%b == 0)
    for x in range(start,start+width,a):
        A = (2*i,x,a)
        logs = []
        for y in range(x,x+a,b):
            B = (2*i+1,y,b)
            tail = packet(y,b,mesh,i+1)
            charge,interrupted = yield from run_inside(tail,(A,B))
            logs.append((B,charge,interrupted))
        done = [B for B,charge,cut in logs if not cut]
        buy = 2*len(done) >= len(logs)
        if buy:
            for B in done:
                yield (A,B)
        for B,charge,cut in logs:
            if buy and not cut:
                t[i] += b
            else:
                t = [s+v for s,v in zip(t,charge)]
    check(sum(t)<=width)
    return t


def frontier(clauses, sides=None):
    """Enumerate inclusion-minimal covers without using the proposed strategy."""
    options = {frozenset()}
    for q in clauses:
        if sides is not None:
            q = [s for s in q if s[0]%2==sides[s[0]//2]]
        new = {u.union([w]) for u in options for w in q}
        options = {u for u in new if not any(v<u for v in new)}
    return options


def counts_by_side(paid,n,pair=False):
    r=[0]*n
    for i,x,v in paid:
        r[i//2 if pair else i] += v
    return tuple(r)


def pareto(set_of_vectors):
    return {v for v in set_of_vectors if not any(
            w!=v and all(x<=y for x,y in zip(w,v)) for w in set_of_vectors)}


def common_charges(clauses,n,width,assigned):
    # Work in twice the time units. A vector must work for every orientation.
    possible={(0,)*n}
    for sides in product((0,1),repeat=n):
        fits=pareto({counts_by_side(u,n,True) for u in frontier(clauses,sides)})
        if assigned is not None:
            check(any(all(cost<=2*a for cost,a in zip(w,assigned)) for w in fits))
        else:
            possible=pareto({tuple(map(max,p,q)) for p in possible for q in fits})
            check(any(sum(p)<=2*width for p in possible))


def visit(factory,assess):
    """Exhaust all answer orders, permitting an already paid slot as a reply."""
    stack=[()]
    total=ends=0
    while stack:
        replies=stack.pop()
        machine=factory()
        queries=[]
        a=None
        for a_new in replies:
            q=machine.send(a)
            check(a_new in q)
            queries.append(q)
            a=a_new
        try:
            q=machine.send(a)
        except StopIteration as end:
            assess(queries,set(replies),end.value)
            ends+=1
        else:
            # All intervals in a query share a point.
            check(max(x for _,x,v in q)<min(x+v for _,x,v in q))
            assess(queries+[q],set(replies),None)
            stack.extend(replies+(s,) for s in q)
        total+=1
    return total,ends


def exercise_cells():
    totals=ends=cases=0
    for mesh in ((2,1),(4,2,1)):
        width=4
        for budget in product(*(range(0,2*width+1,v) for v in mesh)):
            if sum(budget)<width:
                continue
            def assess(clauses,paid,cost):
                vecs=[counts_by_side(u,len(mesh)) for u in frontier(clauses)]
                lim=budget if cost is None else cost
                check(any(sum(w)<=width and all(a<=b for a,b in zip(w,lim)) for w in vecs))
                if cost is not None:
                    check(sum(cost)<=width and all(a<=b for a,b in zip(cost,budget)))
                    z=counts_by_side(paid,len(mesh))
                    check(sum(b*c for b,c in zip(budget,z))>=width*(sum(budget)-width))
            tt,ee=visit(lambda:cells(0,width,mesh,budget),assess)
            cases+=1
            totals+=tt
            ends+=ee
    print('Cell lemma:',cases,'budgets,',totals,'prefixes of runs,',ends,'completed runs')


def exercise_packet():
    totals=ends=0
    tests=[(4,((4,1),)),(4,((4,2),(2,1))),(4,((4,1),(1,1))),
           (2,((2,1),(1,1),(1,1))),(2,((2,2),(2,1),(1,1)))]
    for width,mesh in tests:
        def assess(clauses,paid,t):
            common_charges(clauses,len(mesh),width,t)
            if t is not None:
                check(sum(t)<=width)
                check(all(2*x>=width for x in counts_by_side(paid,len(mesh),True)))
        tt,ee=visit(lambda:packet(0,width,mesh),assess)
        totals+=tt
        ends+=ee
    print('Nested partitions:',totals,'prefixes of runs,',ends,
          'completed runs, all orientations checked')

def exercise_prices(rand):
    """Generate covered requests and check lifetime prices using exact fractions."""
    attempts=changes=tickets=0
    for _ in range(32):
        lengths=list(range(4,12))
        sizes={n:n.bit_length() for n in lengths}
        final={n:rand.randrange(3) for n in lengths}
        a={n:2*sizes[n] for n in lengths}
        D=16*sum(sizes[n]*F(1,2**final[n]) for n in lengths)
        p={(n,r):F(1,2**(4*sizes[n])) for n in lengths for r in range(n)}
        b0=sum(p.values())
        retired=Z=F(0)
        q=defaultdict(F)
        charges=defaultdict(F)
        # One oracle certifies the requests. Each auxiliary input has at most
        # 2^k programs of length k. The words at early positions in lexicographic
        # order are their outputs in this model.
        for turn in range(135):
            if turn<60 and turn%2==0:
                for n in rand.sample(lengths,3):
                    if a[n]>final[n]:
                        a[n]-=1
                        for r in range(n):
                            retired+=p[n,r]
                            p[n,r]/=4
                        changes+=1
            v=rand.randrange(2**max(lengths))
            candidates=[]
            witnesses=[]
            for n in lengths:
                z=v>>(max(lengths)-n)
                choices=[r for r in range(a[n],n) if q[n,r,z]<1]
                if not choices:
                    continue
                r=rand.choice(choices)
                k=r-a[n]
                candidates.append((n,r,z,k))
                if z < 2**(k+1)-1:
                    witnesses.append((n,r,z,k))
            if not witnesses:
                continue
            w=rand.choice(witnesses)
            req=[e for e in candidates if e==w or rand.randrange(3)==0]
            t=min((1-q[n,r,z])*p[n,r]/2**k for n,r,z,k in req)
            check(t>0)
            Z+=t
            charges[w]+=t
            delta=F(0)
            for n,r,z,k in req:
                inc=t*2**k/p[n,r]
                q[n,r,z]+=inc
                dp=t*sizes[n]/(D*2**a[n])
                check(0<dp/p[n,r]==sizes[n]*inc/(D*2**r)<=1)
                check(0<q[n,r,z]<=1)
                p[n,r]+=dp
                delta+=dp
                check(charges[n,r,z,k]*2**k<=p[n,r]*q[n,r,z])
                tickets+=1
            check(any(q[n,r,z]==1 for n,r,z,k in req))
            B=retired+sum(p.values())
            check(delta<=t/16 and Z<=2*B and B<=b0+B/4+Z/16 and 5*B<=8*b0)
            attempts+=1
        for n,r in p:
            check(sum(q[n,r,z] for z in range(2**n))<=8*D*2**r)
    print('Pricing:',attempts,'requests,',changes,'discounts,',tickets,'credit updates')


def exercise_addresses(rand):
    """Model unequal program sizes, resets, prefix addresses and deletion choices."""
    events=steps=0
    for _ in range(120):
        # The address precision can change between (disjoint) time steps.
        seen=defaultdict(set)
        for step in range(4):
            depths=[rand.choice((3,4)),5,rand.choice((6,7)),8]
            table={}
            for t in range(step*64,(step+1)*64):
                bits=format(t,'08b')
                address='10'
                chain=[]
                for i,p in enumerate(depths):
                    name=(i,p,bits[:p])
                    address+=bits[:p].ljust(8,'0')
                    words_here=tuple(address+'0'*j for j in range(1,5))
                    if name in table:
                        check(table[name]==words_here)
                    else:
                        check(words_here[0] not in seen[i])
                        seen[i].add(words_here[0])
                        table[name]=words_here
                    chain.extend(words_here)
                    address+='0000'
                check(all(chain[-1].startswith(w) for w in chain))
                events+=1
            # Assign every selected slot even at full capacity.
            for i in range(4):
                names=[s for s in table if s[0]==i]
                k=rand.randrange(3)
                rand.shuffle(names)
                capacity=[2**k]*4
                for s in names[:2*2**k]:
                    alive=list(range(4))
                    rand.shuffle(alive)
                    offered=[alive[:]]
                    for _ in range(rand.randrange(3)):
                        alive.pop()
                        offered.append(alive[:])
                    choices=[j for j in alive if capacity[j]]
                    check(choices)
                    j=choices[0]
                    capacity[j]-=1
                    check(all(j in r for r in offered))
                    steps+=1
    print('Addresses:',events,'common time points,',steps,'slot assignments')

def exercise_pairs():
    """All possible score splits for four small program lengths."""
    starts=(1,2,3,4)
    nodes=games=0
    def play(queue,reserve,scores,retired,round_no):
        nonlocal nodes,games
        nodes+=1
        if not queue:
            if len(reserve)==1:
                check(scores[reserve[0]]>=F(1))
                games+=1
            else:
                check(sum(scores[i] for i in reserve)>=len(reserve)*F(round_no,2))
                play(tuple(sorted(reserve)),(),scores,retired,round_no+1)
            return
        k,l,*rest=queue
        check(k not in retired and l not in retired)
        # x early words are marked. Each unmarked one has all its
        # 2^(l-k) late extensions marked. Extra late marks are allowed.
        for x in range(2**k+1):
            for y in range((2**k-x)*2**(l-k),2**l+1):
                t=scores.copy()
                t[k]+=F(x,2**k)
                t[l]+=F(y,2**l)
                check(t[k]+t[l]>=scores[k]+scores[l]+1)
                winner=k if t[k]>=t[l] else l
                loser=k+l-winner
                play(tuple(rest),reserve+(winner,),t,retired|{loser},round_no)
    play(starts,(),{i:F(0) for i in starts},set(),1)
    print('Two lengths:',nodes,'states,',games,'complete four-player score histories')

if __name__=='__main__':
    rng=Random(137)
    unequal_games()
    counts()
    upper(rng)
    stopped(rng)

    exercise_cells()
    exercise_packet()
    exercise_prices(rng)
    exercise_addresses(rng)
    exercise_pairs()
