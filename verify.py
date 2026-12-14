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


if __name__=='__main__':
    rng=Random(137)
    unequal_games()
    counts()
    upper(rng)
    stopped(rng)
