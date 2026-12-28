"""Plays NewtonGammon through FIBS sessions.  

    python3 tests/test_fibs.py [picture folder]     test the source
    python3 tests/test_fibs.py -p [picture folder]  test NewtonGammon.pkg"""
import random, sys
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonGammon.pkg')
PICS = sys.argv[1] if len(sys.argv) > 1 else None

def board(opp='bob', length=3, s1=0, s2=1, pts=None, turn=1, mine=(0, 0), theirs=(0, 0), cube=1, d1=1, d2=1,
          colour=1, direction=-1, off=(0, 0), bar=(0, 0), can=0):
    pts = pts or [0,-2,0,0,0,0,5,0,3,0,0,0,-5,5,0,0,0,-3,0,-5,0,0,0,0,2,0]
    h, b = (0, 25) if direction < 0 else (25, 0)
    f = ['board', 'You', opp, length, s1, s2, *pts, turn, *mine, *theirs, cube, d1, d2, 0, colour, direction, h, b, *off, *bar, can, 0, 0, 0]
    return ':'.join(map(str, f))
SAMPLE = 'board:You:someplayer:3:0:1:0:-2:0:0:0:0:5:0:3:0:0:0:-5:5:0:0:0:-3:0:-5:0:0:0:0:2:0:1:6:2:0:0:1:1:1:0:1:-1:0:25:0:0:0:0:2:0:0:0'
assert board('someplayer', mine=(6, 2), can=2) == SAMPLE        # the example in the FIBS client specification

def login(n, glue=True):
    n.click('Connect'); slip = n.slips[-1]
    n.field(slip, 'Name', 'marisa'); n.field(slip, 'Password', 'secret'); n.click('Connect', slip)
    assert not n.slips and [list(n.addr[0]), n.addr[1]] == [[1, 2, 3, 4], 4321]
    n.feed('\xff\xfb\x01\r\nWelcome to FIBS\r\n'); n.run(1000); n.feed('banner\r\nlogin: ')
    assert not n.sent; n.run(1600)
    assert n.take() == ['login NewtonGammon_1.0 1008 marisa secret'], n.sent
    if not glue: n.feed('\r\n')
    n.line('1 marisa 1041253132 192.168.1.308',
           '2 marisa 1 0 0 0 1 1 1 0 2396 0 1 0 0 3457.85 0 0 0 0 0 Australia/Melbourne',
           '3', '+----+', '| 5 board: Welcome, you |', '4',
           '5 bob - - 1 0 1612.86 50 0 1041272421 host client bob@x.org',
           '5 al bob - 1 0 1700.00 9 0 1041272421 host - -', '5 zoe - - 1 0 1801.10 7 0 1 h - -',
           '5 marisa - - 0 0 1500.00 0 0 1 h NewtonGammon_1.0 -', '6')
    n.run(50)
    assert n.take() == ['set boardstyle 3', 'toggle autoboard', 'toggle bell', 'toggle double', 'toggle notify', 'back']
    n.line('** The board will be refreshed'); assert 'Online as marisa' in n.status(), n.status()
    n.run(9000); assert n.v('mineView')[sym('text')] == '2 players ready'

def ok(n):
    assert not getattr(n.ip, 'errors', []), n.ip.errors

def test_session(glue):
    n = Newton(); login(n, glue)
    n.click('Get ready'); n.run(10); assert n.take() == ['toggle ready']
    n.line("** You're now ready to invite or join someone."); assert 'Not ready' in n.buttons()
    # invite, strongest player first
    n.click('Players'); assert [x.split()[0] for x in n.popup[0]] == ['By', 'zoe', 'bob'], n.popup[0]
    n.pick('bob'); n.run(200); n.pick('3 points'); n.run(10); assert n.take() == ['invite bob 3']
    n.line('** You invited bob to a 3 point match.', '** Player bob has joined you for a 3 point match.',
           'Starting a new game with bob.', 'You rolled 6, bob rolled 2', "It's your turn to move.",
           board(mine=(6, 2), can=2), 'Please move 2 pieces.')
    assert n.status() == 'Move 2 checkers', n.status(); assert n.buttons()[0] == 'Resign'
    n.tap(24)
    if PICS and glue: n.shot(PICS + '/select.png')
    assert sorted(t[sym('dest')] for t in n.v('gTargets')) == [16, 18, 22]
    n.tap(18); assert 'Undo' in n.buttons() and 'Send' not in n.buttons()
    n.tap(13); n.tap(13); assert n.v('gMe')[11] == 1 and 'Send' in n.buttons()      # tap twice
    n.click('Undo'); n.tap(24); n.tap(22); n.click('Undo'); n.click('Undo'); assert n.v('gMe')[24] == 2
    n.tap(24); n.tap(16)                                                             # both dice at once
    n.click('Send'); n.run(10); assert n.take() == ['move 24-22 22-16']
    assert n.status() == 'Sending your move...'
    # refused: the steps stay and can be undone
    n.line("** You can't move from 22 to 16"); assert 'Undo' in n.buttons()
    n.click('Undo'); n.click('Undo'); n.tap(24); n.tap(18); n.tap(13); n.tap(11); n.click('Send'); n.run(10)
    assert n.take() == ['move 24-18 13-11']
    p = [0,-2,0,0,0,0,5,0,3,0,0,1,-5,4,0,0,0,-3,1,-5,0,0,0,0,1,0]
    n.line(board(pts=p, turn=-1)); assert n.status() == 'Waiting for bob...' and 'Roll' not in n.buttons()
    n.line('bob rolls 3 and 1.', board(pts=p, turn=-1, theirs=(3, 1)), 'bob moves 17-18 1-4 .')
    p2 = [0,-1,0,0,-1,0,5,0,3,0,0,1,-5,4,0,0,0,-2,-1,-5,0,0,0,0,1,0]
    n.line(board(pts=p2, turn=1, bar=(1, 0)), "It's your turn. Please roll or double")
    assert list(n.v('gMarks')) == [18, 4] and n.buttons()[:2] == ['Roll', 'Double']
    # double, then chat
    n.click('Double'); n.run(10); assert n.take() == ['double']
    n.line('You double. Please wait for bob to accept or reject.'); assert n.status().startswith('Waiting for bob to accept') and 'Roll' not in n.buttons()
    n.line('bob accepts the double. The cube shows 2.', board(pts=p2, bar=(1, 0), cube=2, d1=0)); assert 'Double' not in n.buttons()
    n.line('12 bob good luck: have fun'); assert n.v('gLog')[-1] == 'bob: good luck: have fun'
    n.click('Chat'); s = n.slips[-1]; n.field(s, 'Say', 'thanks!'); n.click('Send', s); n.run(10); assert n.take() == ['tell bob thanks!']
    n.click('Roll'); n.run(10); assert n.take() == ['roll']
    n.line('You roll 5 and 5.', board(pts=p2, bar=(1, 0), cube=2, d1=0, mine=(5, 5), can=0), "You can't move.")
    assert n.status() == "You can't move."
    if PICS and glue: n.shot(PICS + '/game.png')
    # the bar comes first
    n.line(board(pts=p2, turn=-1, bar=(1, 0), cube=2), board(pts=p2, bar=(1, 0), cube=2, mine=(4, 3), can=2))
    n.tap(6); assert n.status() == 'Enter from the bar first.'
    n.tap(25); n.tap(21); n.tap(8); n.tap(5); n.click('Send'); n.run(10); assert n.take() == ['move bar-21 8-5']
    # they double; we accept.  A missing board is asked for.
    n.line("bob doubles. Type 'accept' or 'reject'."); n.line(board(pts=p2, turn=-1, cube=2))
    assert n.status() == 'bob doubles.' and n.buttons()[:2] == ['Accept', 'Reject'], n.status()
    n.click('Accept'); n.run(4100); assert n.take() == ['accept', 'board'], n.sent
    n.line('You accept the double. The cube shows 4.')
    # resigning
    n.line(board(pts=p2, turn=1, cube=4)); n.click('Resign'); n.pick("Don't"); n.run(10); assert n.take() == []
    n.click('Resign'); n.pick('Resign a gammon'); n.run(10); assert n.take() == ['resign g']
    n.line('You want to resign. bob will win 8 points.', 'bob rejects. The game continues.'); assert 'Roll' in n.buttons()
    n.line('You win the game and get 1 point. Congratulations!', "Type 'join' if you want to play the next game, type 'leave' if you don't.")
    assert n.buttons()[:2] == ['Next game', 'Leave'] and n.status().startswith('You win the game')
    n.line(board(pts=p2, turn=1)); assert 'Next game' in n.buttons()                 # a late board changes nothing
    n.click('Next game'); n.run(10); assert 'join' in n.take()
    n.line('** Please wait for bob to join too.', 'Starting a new game with bob.', 'You rolled 1, bob rolled 2', 'bob makes the first move.',
           board(turn=-1, theirs=(2, 1), s1=1)); assert n.status() == 'Waiting for bob...'
    n.line('bob wins the game and gets 2 points. Sorry.', 'bob wins the 3 point match 3-1 .')
    assert n.alerts == ['bob wins the 3 point match 3-1 .'] and n.v('gMode') == sym('lobby')
    # an invitation, with a warning
    n.line('zoe wants to play a 5 point match with you.', "WARNING: Don't accept if you want to continue the saved 3 point match!", "Type 'join zoe' to accept.")
    n.run(1300); t = n.answer('accept'); assert 'saved match' in t; n.run(10); assert n.take() == ['join zoe']
    n.line('** You are now playing a 5 point match with zoe', 'Starting a new game with zoe.', board('zoe', 5, turn=-1))
    n.line('zoe drops connection. The game was saved.'); assert 'saved' in n.status() and n.v('gMode') == sym('lobby')
    # resume by name
    n.click('Players'); n.pick('By name'); s = n.slips[-1]; n.field(s, 'Name', 'zoe'); n.click('Match length', s); n.pick('Resume'); n.run(10)
    assert n.take() == ['invite zoe'] and not n.slips
    n.line('zoe has joined you. Your running match was loaded.', 'turn: zoe.', 'match length: 5'); n.run(4100); assert n.take() == ['board']
    n.line(board('zoe', 5, turn=1)); n.click('Log off'); assert 'save' in n.answer('quit'); n.run(2000)
    assert n.take() == ['bye'] and n.status() == 'Tap Connect to play on FIBS' and 'Connect' in n.buttons()
    ok(n); login(n); ok(n); n.close(n.base)

def test_direction():
    """The same position as X moving 1 -> 24 must look the same and send mirrored numbers."""
    pts = [0,-2,0,0,0,0,5,0,3,0,0,0,-5,5,0,0,0,-3,0,-5,0,0,0,0,2,0]; mir = pts[::-1]
    for colour in (1, -1):
        for d in (1, -1):
            n = Newton(); login(n); n.line('Starting a new game with bob.')
            q = [x * colour for x in (pts if d < 0 else mir)]
            n.line(board(pts=q, colour=colour, direction=d, turn=colour, mine=(6, 5), can=2))
            assert n.v('gMe')[24] == 2 and n.v('gMe')[13] == 5 and n.v('gOpp')[1] == 2
            n.tap(24); n.tap(13); n.click('Send'); n.run(10); assert n.take() == ['move 24-18 18-13' if d < 0 else 'move 1-7 7-12']
            n.line(board(pts=q, colour=colour, direction=d, turn=-colour)); assert n.status().startswith('Waiting'); ok(n)
    # bearing off
    n = Newton(480, 300); login(n)
    p = [0,-2,-3,0,3,2,3] + [0] * 14 + [-3,-3,-2] + [0, 0]
    n.line('Starting a new game with bob.', board(pts=p, mine=(6, 5), can=2, off=(7, 2), cube=2, d2=0))
    if PICS: n.tap(6); n.shot(PICS + '/landscape.png'); n.tap(12)
    n.tap(4); assert n.status() == "That checker can't move."
    n.tap(6); n.tap(0); n.tap(5); n.tap(5); n.click('Send'); n.run(10); assert n.take() == ['move 6-off 5-off']; ok(n)

def test_turn():
    """Turning the screen in a match keeps the match, a move half made, the messages and any slip."""
    n = Newton(); login(n); n.line('Starting a new game with bob.', board(mine=(6, 5), can=2))
    n.line('12 bob ' + 'a message long enough to need several lines ' * 3); n.tap(24)
    n.click('Chat'); n.field(n.slips[-1], 'Say', 'half'); before = n.status(), n.v('logView')[sym('text')], list(n.v('gMe')), n.buttons()
    for w, h in ((480, 274), (320, 434)):
        n.turn(w, h); assert n.v('gNetState') == sym('connected') and len(n.slips) == 1 and list(n.v('gMe')) == before[2]
        assert n.status() == before[0] and n.buttons() == before[3], (n.buttons(), before[3])
        box = n.gbox(n.v('logView')); assert all(len(x) <= max((box[sym('right')] - box[sym('left')]) // 6, 20) for x in n.v('gLog'))
        n.shot('/tmp/_draw.png')
    assert n.v('logView')[sym('text')] == before[1]; n.click('Send', n.slips[-1]); n.run(10); assert n.take() == ['tell bob half']
    n.turn(480, 274); n.tap(18); n.tap(13); n.tap(8); n.click('Send'); n.run(10); assert n.take() == ['move 24-18 13-8']; ok(n)

def test_numbers():
    n = Newton()
    for a, b in (('0', '0'), ('9999', '9999'), ('23643', '23K'), ('866916', '866K'), ('1406870', '1.4M'), ('1037777', '1.0M')):
        assert n.ip.send(n.base, 'ShortNumber', [a]) == b

def test_failures():
    n = Newton(); n.dns = False; n.click('Connect'); s = n.slips[-1]
    n.click('Connect', s); assert 'fill in' in n.alerts.pop()
    n.field(s, 'Name', 'x'); n.field(s, 'Password', 'y'); n.click('Connect', s); n.run(100)
    assert "find the server" in n.alerts.pop() and 'Connect' in n.buttons()
    for bad in ('timeout', 'prompt'):
        n = Newton(); n.click('Connect'); s = n.slips[-1]; n.field(s, 'Name', 'x'); n.field(s, 'Password', 'y'); n.click('Connect', s)
        n.run(6000); n.take()
        if bad == 'prompt': n.feed('login: > 5 bob - - 1 0 1 1 1 1 1 1 1\r\n'); n.run(100)
        n.run(30000); assert len(n.alerts) == 1 and "didn't log you in" in n.alerts[0], n.alerts; ok(n)
    n = Newton(); login(n); n.line('Starting a new game with bob.', board())
    n.ip.send(n.spec, 'completionScript', [None, None, -1]); n.run(100); assert 'closed' in n.alerts[0]; ok(n)

def legal(me, opp, frm, die):          # an independent statement of the rules
    if not me[frm] or (me[25] and frm != 25): return None
    to = frm - die
    if to >= 1: return None if opp[to] > 1 else to
    if any(me[7:26]): return None
    return 0 if to == 0 or not any(me[frm + 1:7]) else None

def test_rules():
    n = Newton(); r = random.Random(4); b = n.base
    for _ in range(1500):
        me, opp = Arr([0] * 26), Arr([0] * 26); hi = r.choice([6, 12, 25])
        for _ in range(r.randint(1, 15)): me[r.randint(1, hi)] += 1
        for _ in range(r.randint(1, 15)):
            q = r.randint(0, 24)
            if q == 0 or not me[q]: opp[q] += 1
        d1, d2 = r.randint(1, 6), r.randint(1, 6); dice = Arr(sorted([d1, d2] if d1 != d2 else [d1] * 4))
        frm = r.choice([i for i in range(1, 26) if me[i]]); out = Arr()
        n.ip.send(b, 'FindTargets', [me, opp, dice, frm, Arr(), len(dice), out])
        want = set()
        def go(me, opp, f, left):
            for i, d in enumerate(left):
                t = legal(me, opp, f, d)
                if t is None: continue
                want.add(t)
                if t: m, o = list(me), list(opp); m[f] -= 1; m[t] += 1; o[t] = 0; go(m, o, t, left[:i] + left[i + 1:])
        go(list(me), list(opp), frm, list(dice))
        assert {t[sym('dest')] for t in out} == want
        for t in out:                       # each path is legal and uses dice we have
            m, o, left = list(me), list(opp), list(dice)
            for f, g, d in t[sym('path')]: assert legal(m, o, f, d) == g; left.remove(d); m[f] -= 1; m[g] += 1; o[g] = 0 if g else o[g]

def test_draw():
    n = Newton(); login(n); n.line('Starting a new game with bob.'); r = random.Random(1)
    for i in range(60):
        n.w, n.h = r.choice([(320, 434), (480, 274), (320, 480), (240, 320)])
        p = [0] * 26
        for c in (1, -1):
            for _ in range(13):
                q = r.randint(1, 24)
                while p[q] * c < 0: q = r.randint(1, 24)
                p[q] += c
        n.line(board(pts=p, mine=(r.randint(1, 6), r.randint(1, 6)), can=2, bar=(r.randint(0, 2), r.randint(0, 2)), off=(r.randint(0, 15), r.randint(0, 15)), cube=2 ** r.randint(0, 6)))
        n.shot('/tmp/_draw.png')
    ok(n)

for t in (lambda: test_session(True), lambda: test_session(False), test_direction, test_turn, test_numbers, test_failures, test_rules, test_draw): t()
print('all tests passed')
