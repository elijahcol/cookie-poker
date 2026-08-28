import random, sys
import pygame

pygame.init()
W, H = 1100, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Cookie Poker 🍪")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 24)
BIG = pygame.font.SysFont("arial", 38, bold=True)
SMALL = pygame.font.SysFont("arial", 18)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = list(range(2, 15))
RANK_NAMES = {11:"J",12:"Q",13:"K",14:"A"}

def card_text(c):
    r,s=c
    return f"{RANK_NAMES.get(r,str(r))}{s}"

def new_deck():
    return [(r,s) for s in SUITS for r in RANKS]

def best_score(cards):
    # Simple 5-card evaluator, enough for friendly offline play.
    from itertools import combinations
    best=(-1,)
    for five in combinations(cards,5):
        ranks=sorted([c[0] for c in five], reverse=True)
        counts={r:ranks.count(r) for r in set(ranks)}
        flush=len({c[1] for c in five})==1
        uniq=sorted(set(ranks), reverse=True)
        if 14 in uniq: uniq.append(1)
        straight_high=None
        for i in range(len(uniq)-4):
            seq=uniq[i:i+5]
            if seq[0]-seq[4]==4:
                straight_high=seq[0]; break
        groups=sorted(((n,r) for r,n in counts.items()), reverse=True)
        if straight_high and flush: score=(8,straight_high)
        elif groups[0][0]==4: score=(7,groups[0][1],max(r for r in ranks if r!=groups[0][1]))
        elif sorted(counts.values())==[2,3]:
            score=(6,max(r for r,n in counts.items() if n==3),max(r for r,n in counts.items() if n==2))
        elif flush: score=(5,*ranks)
        elif straight_high: score=(4,straight_high)
        elif groups[0][0]==3: score=(3,groups[0][1],*sorted([r for r in ranks if r!=groups[0][1]],reverse=True))
        elif list(counts.values()).count(2)==2:
            pairs=sorted([r for r,n in counts.items() if n==2],reverse=True)
            kicker=max(r for r,n in counts.items() if n==1)
            score=(2,*pairs,kicker)
        elif groups[0][0]==2:
            p=groups[0][1]
            score=(1,p,*sorted([r for r in ranks if r!=p],reverse=True))
        else: score=(0,*ranks)
        if score>best: best=score
    return best

class Player:
    def __init__(self,name,cookies,bot=False):
        self.name=name; self.cookies=cookies; self.bot=bot
        self.hand=[]; self.folded=False; self.current=0

players=[
    Player("You",100),
    Player("Chip",100,True),
    Player("Choco",100,True),
    Player("Sprinkle",100,True),
]
deck=[]; community=[]; pot=0; stage="preflop"; message="Welcome to Cookie Poker!"
slider=10
hand_active=False
reveal=False

def start_hand():
    global deck,community,pot,stage,message,hand_active,reveal,slider
    deck=new_deck(); random.shuffle(deck); community=[]; pot=0; stage="preflop"; hand_active=True; reveal=False; slider=10
    for p in players: p.hand=[]; p.folded=False; p.current=0
    for _ in range(2):
        for p in players: p.hand.append(deck.pop())
    message="Cards dealt! Choose an action."
    for p in players[1:]:
        amount=random.choice([5,10,15])
        p.current=amount; p.cookies-=amount; pot+=amount

def next_stage():
    global stage, community, message, reveal
    if stage=="preflop":
        community.extend([deck.pop() for _ in range(3)]); stage="flop"; message="Flop!"
    elif stage=="flop":
        community.append(deck.pop()); stage="turn"; message="Turn!"
    elif stage=="turn":
        community.append(deck.pop()); stage="river"; message="River!"
    else:
        finish_hand()

def finish_hand():
    global message, hand_active, reveal
    reveal=True; hand_active=False
    alive=[p for p in players if not p.folded]
    if not alive: return
    winner=max(alive,key=lambda p:best_score(p.hand+community))
    winner.cookies+=pot
    message=f"{winner.name} wins the cookie jar: {pot} cookies!"

def player_action(action):
    global pot,message
    if not hand_active: return
    me=players[0]
    if action=="fold":
        me.folded=True; message="You folded. Press New Hand to play again."
        finish_hand(); return
    amount=0 if action=="check" else slider
    if action=="bet":
        amount=min(amount,me.cookies)
        me.cookies-=amount; pot+=amount
    if action=="check": message="You checked. The table moves on."
    else: message=f"You put {amount} cookies into the jar."
    for p in players[1:]:
        if not p.folded:
            decision=random.random()
            if decision<0.18 and stage!="river": p.folded=True
            elif decision<0.75:
                a=min(random.choice([5,10,15]),p.cookies); p.cookies-=a; pot+=a
    next_stage()

def text(t,x,y,font=FONT):
    screen.blit(font.render(t,True,(70,45,25)),(x,y))

def button(rect,label,enabled=True):
    pygame.draw.rect(screen,(255,224,150) if enabled else (210,190,150),rect,border_radius=12)
    pygame.draw.rect(screen,(110,75,40),rect,2,border_radius=12)
    surf=FONT.render(label,True,(70,45,25)); screen.blit(surf,surf.get_rect(center=rect.center))

def draw_card(c,x,y,hidden=False):
    r=pygame.Rect(x,y,76,105)
    pygame.draw.rect(screen,(255,250,235),r,border_radius=8)
    pygame.draw.rect(screen,(80,55,35),r,2,border_radius=8)
    text("🍪" if hidden else card_text(c),x+10,y+35,BIG if hidden else FONT)

def draw():
    screen.fill((248,232,190))
    pygame.draw.rect(screen,(94,150,83),(0,0,W,H//2))
    pygame.draw.rect(screen,(228,199,135),(0,H//2,W,H//2))
    text("🍪 COOKIE POKER",25,18,BIG)
    text(f"Cookie Jar: {pot} 🍪",820,25,FONT)

    positions=[(465,80),(820,230),(465,440),(110,230)]
    for i,p in enumerate(players):
        x,y=positions[i]
        text(f"{p.name}: {p.cookies} 🍪",x,y-35,FONT)
        for j,c in enumerate(p.hand):
            hidden=(i!=0 and not reveal)
            draw_card(c if not hidden else (0,""),x+j*82,y,hidden)

    text("Community",465,255,FONT)
    for j,c in enumerate(community): draw_card(c,260+j*82,295)

    text(message,25,535,FONT)
    text("Your hand:",25,580,FONT)
    for j,c in enumerate(players[0].hand): draw_card(c,150+j*82,565)

    button(pygame.Rect(720,555,105,50),f"Bet {slider}")
    button(pygame.Rect(835,555,105,50),"Check")
    button(pygame.Rect(950,555,120,50),"Fold")
    button(pygame.Rect(25,635,150,45),"New Hand")
    text(f"Bet size: {slider} 🍪",730,625,SMALL)
    pygame.draw.rect(screen,(245,215,160),(730,650,340,15),border_radius=8)
    pygame.draw.circle(screen,(110,75,40),(730+(slider-5)*22,657),9)

running=True
while running:
    for e in pygame.event.get():
        if e.type==pygame.QUIT: running=False
        elif e.type==pygame.KEYDOWN:
            if e.key==pygame.K_LEFT: slider=max(5,slider-5)
            if e.key==pygame.K_RIGHT: slider=min(20,slider+5)
        elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            x,y=e.pos
            if pygame.Rect(25,635,150,45).collidepoint(x,y): start_hand()
            elif pygame.Rect(720,555,105,50).collidepoint(x,y): player_action("bet")
            elif pygame.Rect(835,555,105,50).collidepoint(x,y): player_action("check")
            elif pygame.Rect(950,555,120,50).collidepoint(x,y): player_action("fold")
            elif 730<=x<=1070 and 645<=y<=670:
                slider=max(5,min(20,5+round((x-730)/22)*5))
    draw(); pygame.display.flip(); clock.tick(60)
pygame.quit()
