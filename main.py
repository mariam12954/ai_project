import pygame
import sys
import math
import random
import time
from collections import defaultdict

pygame.init()
WIDTH, HEIGHT = 1280, 790
PANEL_W = 320
GRAPH_W = WIDTH - PANEL_W
FPS = 60

# ── COLOR PALETTE (Blue & Black theme) ────────────────────────────────────────
BG_CREAM    = (240, 245, 252)   # light blue-white background
BG_WARM     = (224, 232, 245)   # slightly deeper blue-white
PANEL_CREAM = (245, 248, 255)   # panel background
PANEL_LINE  = (185, 205, 230)   # panel borders

CARD_BG     = (235, 242, 252)

INK         = ( 10,  18,  35)   # near-black ink
INK2        = ( 45,  72, 115)   # dark blue
INK3        = (100, 130, 175)   # mid blue-grey

ACCENT_OR   = ( 20,  80, 180)   # primary blue (replaces orange)
ACCENT_TL   = ( 10,  30,  80)   # deep navy (replaces teal)
ACCENT_PL   = ( 55, 120, 220)   # bright blue (replaces purple)

BTN_BASE    = (205, 220, 240)
BTN_HOV     = (180, 205, 235)
BTN_ACT     = ( 20,  80, 180)   # blue active

SUCCESS_C   = ( 20, 100, 200)   # blue for success
ERROR_C     = ( 10,  20,  60)   # very dark navy for error
WARN_C      = ( 60, 100, 170)   # mid blue for warning

EDGE_UNCO   = (155, 175, 205)

# ── VERTEX COLORS (blue & black only) ─────────────────────────────────────────
VCOLS = [
    ( 20,  80, 180),   # primary blue
    ( 10,  18,  35),   # near-black
    ( 55, 130, 230),   # bright blue
    ( 30,  30,  60),   # dark navy-black
    ( 90, 160, 240),   # light blue
    (  5,  10,  25),   # deep black
    ( 70, 110, 200),   # medium blue
    ( 15,  40,  90),   # dark blue-black
]

GRAPHS = {
    "Pentagon + Star (Petersen)": {
        "vertices": 10,
        "edges": [(0,1),(1,2),(2,3),(3,4),(4,0),
                  (5,7),(7,9),(9,6),(6,8),(8,5),
                  (0,5),(1,6),(2,7),(3,8),(4,9)],
        "chromatic": 3,
        "desc": "Classic Petersen graph. 10 vertices, 15 edges. chi=3",
    },
    "Complete K5": {
        "vertices": 5,
        "edges": [(i,j) for i in range(5) for j in range(i+1,5)],
        "chromatic": 5,
        "desc": "Every vertex connects to every other. chi=5",
    },
    "Cycle C6": {
        "vertices": 6,
        "edges": [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)],
        "chromatic": 2,
        "desc": "6-node cycle. Even cycles are 2-colorable. chi=2",
    },
    "Bipartite K3,3": {
        "vertices": 6,
        "edges": [(0,3),(0,4),(0,5),(1,3),(1,4),(1,5),(2,3),(2,4),(2,5)],
        "chromatic": 2,
        "desc": "Two groups fully connected to each other. chi=2",
    },
    "Wheel W6": {
        "vertices": 7,
        "edges": [(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
                  (1,2),(2,3),(3,4),(4,5),(5,6),(6,1)],
        "chromatic": 4,
        "desc": "Central hub connected to all ring nodes. chi=4",
    },
    "Grid 3x3": {
        "vertices": 9,
        "edges": [(0,1),(1,2),(3,4),(4,5),(6,7),(7,8),
                  (0,3),(3,6),(1,4),(4,7),(2,5),(5,8)],
        "chromatic": 2,
        "desc": "3x3 lattice — checkerboard pattern. chi=2",
    },
    "Bull Graph": {
        "vertices": 5,
        "edges": [(0,1),(0,2),(1,2),(1,3),(2,4)],
        "chromatic": 3,
        "desc": "Triangle with two pendant edges. chi=3",
    },
    "Dodecahedron (20v)": {
        "vertices": 20,
        "edges": [
            (0,1),(1,2),(2,3),(3,4),(4,0),
            (0,5),(1,6),(2,7),(3,8),(4,9),
            (5,10),(6,11),(7,12),(8,13),(9,14),
            (10,11),(11,12),(12,13),(13,14),(14,10),
            (10,15),(11,16),(12,17),(13,18),(14,19),
            (15,16),(16,17),(17,18),(18,19),(19,15),
        ],
        "chromatic": 3,
        "desc": "3D dodecahedron flattened. 20 vertices, 30 edges. chi=3",
    },
}

def circular_layout(n, cx, cy, r):
    pos = {}
    for i in range(n):
        a = math.pi/2 + 2*math.pi*i/n
        pos[i] = (cx + r*math.cos(a), cy - r*math.sin(a))
    return pos

def petersen_layout(cx, cy):
    pos = {}
    for i in range(5):
        a = math.pi/2 + 2*math.pi*i/5
        pos[i]   = (cx + 210*math.cos(a), cy - 210*math.sin(a))
    for i in range(5):
        a = math.pi/2 + 2*math.pi*i/5 + math.pi/5
        pos[5+i] = (cx + 105*math.cos(a), cy - 105*math.sin(a))
    return pos

def grid_layout(cx, cy, sp=105):
    pos = {}
    for r in range(3):
        for c in range(3):
            pos[r*3+c] = (cx - sp + c*sp, cy - sp + r*sp)
    return pos

def dodecahedron_layout(cx, cy):
    pos = {}
    for i in range(5):
        a = math.pi/2 + 2*math.pi*i/5
        pos[i]    = (cx + 205*math.cos(a), cy - 205*math.sin(a))
    for i in range(5):
        a = math.pi/2 + 2*math.pi*i/5
        pos[5+i]  = (cx + 135*math.cos(a), cy - 135*math.sin(a))
    for i in range(5):
        a = math.pi/2 + 2*math.pi*(i+0.5)/5
        pos[10+i] = (cx + 135*math.cos(a), cy - 135*math.sin(a))
    for i in range(5):
        a = math.pi/2 + 2*math.pi*i/5
        pos[15+i] = (cx +  68*math.cos(a), cy -  68*math.sin(a))
    return pos

def get_layout(name, n, cx, cy):
    if name == "Pentagon + Star (Petersen)": return petersen_layout(cx, cy)
    if name == "Grid 3x3":                   return grid_layout(cx, cy)
    if name == "Dodecahedron (20v)":          return dodecahedron_layout(cx, cy)
    r = max(120, min(225, 75 + n*22))
    return circular_layout(n, cx, cy, r)


# ── BACKTRACKING SOLVER ────────────────────────────────────────────────────────
class BacktrackingSolver:
    def __init__(self, n, edges, max_colors):
        self.n = n
        self.adj = defaultdict(set)
        for u,v in edges:
            self.adj[u].add(v); self.adj[v].add(u)
        self.max_colors = max_colors
        self.coloring = [-1]*n
        self.steps = []
        self.solved = False
        self.nodes_explored = 0

    def is_safe(self, v, c):
        # Check if color c can be assigned to vertex v without conflict.
        # A color is safe if none of v's neighbors already use color c.
        return all(self.coloring[nb] != c for nb in self.adj[v])

    def _solve(self, v=0):
        # Base case: all vertices have been assigned a valid color.
        if v == self.n:
            return True

        # Try each available color (0 .. current_k-1) for vertex v.
        for c in range(self.current_k):
            if self.is_safe(v, c):
                # Assign color and record the forward step for animation.
                self.coloring[v] = c
                self.nodes_explored += 1
                self.steps.append((list(self.coloring), v, True))

                # Recurse to the next vertex.
                if self._solve(v + 1):
                    return True

                # Backtrack: remove color and record the backtrack step.
                self.coloring[v] = -1
                self.steps.append((list(self.coloring), v, False))

        return False  # No valid color found for this vertex → trigger backtrack

    def run(self):
        t0 = time.perf_counter()

        # ── BUG FIX ──────────────────────────────────────────────────────────
        # Previously the loop used self.max_colors inside _solve regardless of
        # which k we were testing, so every iteration effectively tried the
        # same (largest) color budget.  We now store the active budget in
        # self.current_k so _solve always respects the current trial value.
        # ─────────────────────────────────────────────────────────────────────
        for k in range(1, self.max_colors + 1):
            self.current_k = k          # <- active color budget for this trial
            self.coloring = [-1] * self.n
            self.steps = []
            self.nodes_explored = 0

            if self._solve():
                self.solved = True
                self.time_taken = time.perf_counter() - t0
                self.chromatic = k
                return k

        self.time_taken = time.perf_counter() - t0
        return -1


# ── GENETIC ALGORITHM SOLVER ──────────────────────────────────────────────────
class GeneticSolver:
    def __init__(self, n, edges, max_colors, pop_size=60, generations=250, mutation_rate=0.05):
        self.n = n
        self.adj = defaultdict(set)
        for u,v in edges:
            self.adj[u].add(v); self.adj[v].add(u)
        self.K = max_colors
        self.pop_size = pop_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.steps = []
        self.fitness_history = []   # list of (gen, best_fitness, avg_fitness)
        self.solved = False

    def _rand(self):
        # Generate a random individual: each gene is a random color index in [0, K).
        return [random.randint(0, self.K-1) for _ in range(self.n)]

    def _fit(self, ind):
        # Fitness function: count the number of conflicting edges.
        # A conflict occurs when two adjacent vertices share the same color.
        # Goal: minimize this value to 0 (a valid coloring).
        return sum(1 for u in range(self.n) for v in self.adj[u] if u < v and ind[u] == ind[v])

    def _cross(self, a, b):
        # Single-point crossover: combine parent a (up to cut point)
        # with parent b (from cut point onward) to produce one child.
        pt = random.randint(1, self.n-1)
        return a[:pt] + b[pt:]

    def _mut(self, ind):
        # Mutation: for each gene, randomly reassign a new color with
        # probability mutation_rate.  This introduces diversity and helps
        # the population escape local optima.
        ind = ind[:]
        for i in range(self.n):
            if random.random() < self.mutation_rate:
                ind[i] = random.randint(0, self.K-1)
        return ind

    def run(self):
        t0 = time.perf_counter()

        # Initialise population with random colorings.
        pop = [self._rand() for _ in range(self.pop_size)]

        for gen in range(self.generations):
            # Sort by fitness (ascending) so pop[0] is the best individual.
            pop.sort(key=self._fit)
            best = pop[0]
            bf   = self._fit(best)
            avg_f = sum(self._fit(ind) for ind in pop) / len(pop)

            # Record generation snapshot for animation and the fitness plot.
            self.steps.append((gen, list(best), bf, len(set(best))))
            self.fitness_history.append((gen, bf, avg_f))

            # Stop early if a valid coloring (zero conflicts) is found.
            if bf == 0:
                self.solved = True
                break

            # Elitism: carry the top individuals unchanged into the next gen.
            elite = max(2, int(self.pop_size * 0.15))
            new_pop = pop[:elite]

            # Fill the rest of the new population via crossover + mutation.
            while len(new_pop) < self.pop_size:
                p1, p2 = random.choices(pop[:self.pop_size // 2], k=2)
                new_pop.append(self._mut(self._cross(p1, p2)))

            pop = new_pop

        self.time_taken = time.perf_counter() - t0
        self.best_coloring = pop[0]
        self.best_fitness  = self._fit(pop[0])

        # NOTE: chi = len(set(colors)) gives the number of distinct colors used
        # by the GA's best solution.  This is NOT guaranteed to equal the true
        # chromatic number because the GA is a heuristic, not an exact solver.
        self.chromatic = len(set(pop[0])) if self.best_fitness == 0 else -1
        return self.chromatic


def lerp(a, b, t):
    return tuple(int(a[i]+(b[i]-a[i])*max(0,min(1,t))) for i in range(3))

def rrect(surf, color, rect, r=10, bw=0, bc=None):
    pygame.draw.rect(surf, color, rect, border_radius=r)
    if bw and bc:
        pygame.draw.rect(surf, bc, rect, bw, border_radius=r)

def soft_shadow(surf, rect, r=12, depth=4):
    for d in range(depth, 0, -1):
        alpha = 18-d*3
        s2 = pygame.Surface((rect[2]+d*2, rect[3]+d*2), pygame.SRCALPHA)
        pygame.draw.rect(s2, (20,40,80,alpha), s2.get_rect(), border_radius=r+d)
        surf.blit(s2, (rect[0]-d, rect[1]+d))

def draw_node_glow(surf, pos, r, color, strength=80):
    gs = pygame.Surface((r*5, r*5), pygame.SRCALPHA)
    cx, cy = r*5//2, r*5//2
    for ex in range(10, 0, -1):
        a = int(strength*ex/10)
        pygame.draw.circle(gs, (*color, a), (cx, cy), r+ex*2)
    surf.blit(gs, (pos[0]-cx, pos[1]-cy), special_flags=pygame.BLEND_RGBA_ADD)

def vgrad(surf, rect, top, bot):
    x,y,w,h = rect
    for row in range(h):
        pygame.draw.line(surf, lerp(top,bot,row/max(1,h)), (x,y+row),(x+w-1,y+row))


class Particle:
    def __init__(self, x, y, col):
        a = random.uniform(0, 2*math.pi)
        sp = random.uniform(1.2, 4.5)
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = math.cos(a)*sp, math.sin(a)*sp - 2.0
        self.life = 1.0
        self.decay = random.uniform(0.022, 0.055)
        self.col = col[:3]
        self.r = random.randint(3, 7)

    def update(self):
        self.x += self.vx; self.y += self.vy; self.vy += 0.13
        self.life -= self.decay
        return self.life > 0

    def draw(self, surf):
        s2 = pygame.Surface((self.r*2+2, self.r*2+2), pygame.SRCALPHA)
        pygame.draw.circle(s2, (*self.col, int(self.life*220)), (self.r+1,self.r+1), self.r)
        surf.blit(s2, (int(self.x-self.r), int(self.y-self.r)))


class Btn:
    def __init__(self, rect, label, font, col=BTN_BASE, hov=BTN_HOV, act=BTN_ACT,
                 tc=INK, r=9):
        self.rect = pygame.Rect(rect)
        self.label = label; self.font = font
        self.col=col; self.hov=hov; self.act=act; self.tc=tc; self.r=r
        self.is_active = False
        self._a = 0.0

    def update(self, mouse, dt):
        h = self.rect.collidepoint(mouse)
        target = 1.0 if (h or self.is_active) else 0.0
        self._a += (target-self._a)*min(1, dt*14)

    def draw(self, surf):
        if self.is_active:
            c = self.act; tc = (255,255,255)
        else:
            c = lerp(self.col, self.hov, self._a); tc = self.tc
        soft_shadow(surf, self.rect, self.r, 3)
        rrect(surf, c, self.rect, self.r, 1, lerp(PANEL_LINE, ACCENT_OR, self._a))
        hi = pygame.Surface((self.rect.w-4, 5), pygame.SRCALPHA)
        hi.fill((255,255,255, int(60+40*self._a)))
        surf.blit(hi, (self.rect.x+2, self.rect.y+2))
        txt = self.font.render(self.label, True, tc if self.is_active else self.tc)
        surf.blit(txt, txt.get_rect(center=self.rect.center))

    def clicked(self, ev):
        return ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1 and self.rect.collidepoint(ev.pos)


class Slider:
    def __init__(self, x, y, w, mn, mx, val, label, font):
        self.rect = pygame.Rect(x, y, w, 6)
        self.mn=mn; self.mx=mx; self.value=val
        self.label=label; self.font=font; self.drag=False

    @property
    def kx(self):
        return self.rect.x + int((self.value-self.mn)/(self.mx-self.mn)*self.rect.w)

    def draw(self, surf):
        pygame.draw.rect(surf, PANEL_LINE, self.rect, border_radius=3)
        fw = self.kx - self.rect.x
        if fw > 0:
            pygame.draw.rect(surf, ACCENT_OR,
                             (self.rect.x, self.rect.y, fw, self.rect.h), border_radius=3)
        pygame.draw.circle(surf, INK2,       (self.kx, self.rect.centery), 10)
        pygame.draw.circle(surf, ACCENT_OR,  (self.kx, self.rect.centery),  7)
        pygame.draw.circle(surf, (255,255,255),(self.kx,self.rect.centery), 3)
        lbl = self.font.render(f"{self.label}: {self.value}", True, INK2)
        surf.blit(lbl, (self.rect.x, self.rect.y-17))

    def handle(self, ev):
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            if math.hypot(ev.pos[0]-self.kx, ev.pos[1]-self.rect.centery) < 14:
                self.drag = True
        if ev.type==pygame.MOUSEBUTTONUP: self.drag = False
        if ev.type==pygame.MOUSEMOTION and self.drag:
            t = (ev.pos[0]-self.rect.x)/self.rect.w
            self.value = int(self.mn + max(0,min(1,t))*(self.mx-self.mn))


# ── GA PERFORMANCE PLOT SCREEN ────────────────────────────────────────────────
class GAPlotScreen:
    def __init__(self, screen):
        self.screen = screen
        self.fitness_history = []
        self.graph_name = ""
        self.solved = False
        self.best_fitness = 0
        self.chromatic = -1
        self.time_ms = 0.0
        self.t = 0.0

        self.fT  = pygame.font.SysFont("georgia",  22, bold=True)
        self.fH  = pygame.font.SysFont("georgia",  14, bold=True)
        self.fS  = pygame.font.SysFont("consolas", 11)
        self.fM  = pygame.font.SysFont("consolas", 13)

        self.btn_back = Btn((WIDTH//2-110, HEIGHT-60, 220, 40),
                            "< Back to Solver", self.fM,
                            col=BTN_BASE, hov=BTN_HOV, act=ACCENT_OR, tc=INK, r=10)

        self.plot_x = 90
        self.plot_y = 110
        self.plot_w = WIDTH - 180
        self.plot_h = HEIGHT - 230

    def set_data(self, fitness_history, graph_name, solved, best_fitness, chromatic, time_ms):
        self.fitness_history = fitness_history
        self.graph_name = graph_name
        self.solved = solved
        self.best_fitness = best_fitness
        self.chromatic = chromatic
        self.time_ms = time_ms

    def update(self, dt):
        self.t += dt
        self.btn_back.update(pygame.mouse.get_pos(), dt)

    def handle(self, ev):
        if self.btn_back.clicked(ev): return "app"
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: return "app"
        return None

    def draw(self):
        s = self.screen
        vgrad(s, (0, 0, WIDTH, HEIGHT), BG_CREAM, BG_WARM)

        title = self.fT.render("Genetic Algorithm — Fitness Curve", True, ACCENT_PL)
        s.blit(title, title.get_rect(center=(WIDTH//2, 30)))

        sub = self.fS.render(
            f"Graph: {self.graph_name}   |   "
            f"Generations run: {len(self.fitness_history)}   |   "
            f"Time: {self.time_ms:.1f} ms   |   "
            f"Best conflicts: {self.best_fitness}   |   "
            f"{'Solved — chi = ' + str(self.chromatic) if self.solved else 'Not fully solved'}",
            True, INK2)
        s.blit(sub, sub.get_rect(center=(WIDTH//2, 62)))

        if not self.fitness_history:
            msg = self.fH.render("No GA data available. Run the Genetic Algorithm first.", True, INK3)
            s.blit(msg, msg.get_rect(center=(WIDTH//2, HEIGHT//2)))
            self.btn_back.draw(s)
            return

        px = self.plot_x
        py = self.plot_y
        pw = self.plot_w
        ph = self.plot_h

        card = pygame.Rect(px - 20, py - 20, pw + 40, ph + 40)
        soft_shadow(s, card, 14, 5)
        rrect(s, PANEL_CREAM, card, 14, 1, PANEL_LINE)

        all_best = [h[1] for h in self.fitness_history]
        all_avg  = [h[2] for h in self.fitness_history]
        max_fit  = max(max(all_best), max(all_avg), 1)
        n_gens   = len(self.fitness_history)

        grid_steps = 5
        for gi in range(grid_steps + 1):
            gy = py + ph - int(gi / grid_steps * ph)
            val = int(gi / grid_steps * max_fit)
            pygame.draw.line(s, PANEL_LINE, (px, gy), (px + pw, gy), 1)
            lbl = self.fS.render(str(val), True, INK3)
            s.blit(lbl, (px - lbl.get_width() - 6, gy - 7))

        tick_count = min(10, n_gens)
        for ti in range(tick_count + 1):
            gx = px + int(ti / tick_count * pw)
            gen_val = int(ti / tick_count * (n_gens - 1))
            pygame.draw.line(s, PANEL_LINE, (gx, py), (gx, py + ph), 1)
            lbl = self.fS.render(str(gen_val), True, INK3)
            s.blit(lbl, (gx - lbl.get_width()//2, py + ph + 6))

        y_lbl = self.fH.render("Conflicts (Fitness)", True, INK2)
        y_lbl_rot = pygame.transform.rotate(y_lbl, 90)
        s.blit(y_lbl_rot, (px - 58, py + ph//2 - y_lbl_rot.get_height()//2))

        x_lbl = self.fH.render("Generation", True, INK2)
        s.blit(x_lbl, x_lbl.get_rect(center=(px + pw//2, py + ph + 30)))

        avg_pts = []
        for i, (gen, bf, af) in enumerate(self.fitness_history):
            gx = px + int(i / max(1, n_gens - 1) * pw)
            gy = py + ph - int(af / max_fit * ph)
            avg_pts.append((gx, gy))
        if len(avg_pts) >= 2:
            pygame.draw.lines(s, lerp(ACCENT_PL, (255,255,255), 0.5), False, avg_pts, 2)

        best_pts = []
        for i, (gen, bf, af) in enumerate(self.fitness_history):
            gx = px + int(i / max(1, n_gens - 1) * pw)
            gy = py + ph - int(bf / max_fit * ph)
            best_pts.append((gx, gy))
        if len(best_pts) >= 2:
            pygame.draw.lines(s, ACCENT_PL, False, best_pts, 3)

        solved_gen = None
        for i, (gen, bf, af) in enumerate(self.fitness_history):
            if bf == 0:
                solved_gen = i
                break

        if solved_gen is not None:
            sgx = px + int(solved_gen / max(1, n_gens - 1) * pw)
            pygame.draw.line(s, SUCCESS_C, (sgx, py), (sgx, py + ph), 2)
            tag = self.fS.render(f"Solved @ gen {solved_gen}", True, SUCCESS_C)
            tx = min(sgx + 4, px + pw - tag.get_width() - 4)
            s.blit(tag, (tx, py + 4))

        dot_step = max(1, n_gens // 40)
        for i, (gx, gy) in enumerate(best_pts):
            if i % dot_step == 0 or i == len(best_pts)-1:
                pygame.draw.circle(s, ACCENT_PL, (gx, gy), 4)
                pygame.draw.circle(s, PANEL_CREAM, (gx, gy), 2)

        leg_x = px + pw - 200
        leg_y = py + 10
        rrect(s, PANEL_CREAM, (leg_x - 8, leg_y - 6, 210, 50), 8, 1, PANEL_LINE)
        pygame.draw.line(s, ACCENT_PL, (leg_x, leg_y + 8), (leg_x + 30, leg_y + 8), 3)
        s.blit(self.fS.render("Best Fitness (conflicts)", True, INK2), (leg_x + 36, leg_y + 1))
        pygame.draw.line(s, lerp(ACCENT_PL,(255,255,255),0.5),
                         (leg_x, leg_y + 26), (leg_x + 30, leg_y + 26), 2)
        s.blit(self.fS.render("Average Fitness", True, INK2), (leg_x + 36, leg_y + 19))

        pygame.draw.rect(s, INK3, (px, py, pw, ph), 1)
        self.btn_back.draw(s)


# ── SPLASH SCREEN ─────────────────────────────────────────────────────────────
class SplashScreen:
    def __init__(self, screen):
        self.screen = screen
        self.t = 0.0
        self.particles = []
        self.sp_t = 0.0
        self.fH   = pygame.font.SysFont("georgia",   72, bold=True)
        self.fB   = pygame.font.SysFont("georgia",   28, bold=True)
        self.fM   = pygame.font.SysFont("consolas",  15)
        self.fS   = pygame.font.SysFont("consolas",  12)

        self.btn_start = Btn((WIDTH//2-140, HEIGHT-178, 280, 60),
                             "PLAY  /  START", self.fB,
                             col=(210,225,245), hov=(190,210,240), act=ACCENT_OR,
                             tc=INK, r=14)
        self.btn_about = Btn((WIDTH//2-100, HEIGHT-102, 200, 38),
                             "i   ABOUT", self.fS,
                             col=BTN_BASE, hov=BTN_HOV, act=ACCENT_TL,
                             tc=INK2, r=10)

        random.seed(77)
        self.bg_nd = [[random.randint(60,WIDTH-60), random.randint(60,HEIGHT-60),
                       random.choice(VCOLS), random.uniform(10,22),
                       random.uniform(-0.3,0.3), random.uniform(-0.3,0.3)]
                      for _ in range(14)]
        self.bg_eg = [(i,j) for i in range(14) for j in range(i+1,14)
                      if random.random()<0.18]
        random.seed()

    def update(self, dt):
        self.t += dt; self.sp_t += dt
        if self.sp_t > 0.07:
            self.sp_t = 0
            for nd in self.bg_nd:
                if random.random()<0.05:
                    self.particles.append(Particle(nd[0],nd[1],nd[2]))
        self.particles = [p for p in self.particles if p.update()]
        for nd in self.bg_nd:
            nd[0]+=nd[4]; nd[1]+=nd[5]
            if nd[0]<50 or nd[0]>WIDTH-50:  nd[4]*=-1
            if nd[1]<50 or nd[1]>HEIGHT-50: nd[5]*=-1
        m = pygame.mouse.get_pos()
        self.btn_start.update(m, dt); self.btn_about.update(m, dt)

    def draw(self):
        s = self.screen
        vgrad(s,(0,0,WIDTH,HEIGHT), BG_CREAM, (224,232,245))

        ov = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        for i,j in self.bg_eg:
            n1,n2 = self.bg_nd[i], self.bg_nd[j]
            d = math.hypot(n1[0]-n2[0],n1[1]-n2[1])
            a = max(0,min(80,int(80*(1-d/500))))
            c = lerp(n1[2],n2[2],0.5)
            pygame.draw.line(ov,(*c,a),(int(n1[0]),int(n1[1])),(int(n2[0]),int(n2[1])),2)
        s.blit(ov,(0,0))
        for nd in self.bg_nd:
            px,py = int(nd[0]),int(nd[1])
            r = int(nd[3])
            draw_node_glow(s,(px,py),r,nd[2],40)
            pygame.draw.circle(s, nd[2], (px,py), r)
            pygame.draw.circle(s, lerp(nd[2],(255,255,255),0.5),(px,py),r,2)
        for p in self.particles: p.draw(s)

        pulse = 0.94+0.06*math.sin(self.t*2.0)
        ts = self.fH.render("GRAPH COLORING", True, ACCENT_OR)
        sw,sh = int(ts.get_width()*pulse), int(ts.get_height()*pulse)
        scaled = pygame.transform.smoothscale(ts,(sw,sh))
        s.blit(scaled,(WIDTH//2-sw//2, HEIGHT//2-215))

        sub = self.fB.render("S O L V E R   ·   AI  Project", True, INK)
        s.blit(sub, sub.get_rect(center=(WIDTH//2, HEIGHT//2-120)))

        tag = self.fM.render("Backtracking Algorithm  &  Genetic Algorithm ", True, INK2)
        s.blit(tag, tag.get_rect(center=(WIDTH//2, HEIGHT//2-82)))

        hint = self.fS.render("Press ESC anytime to return here", True, INK3)
        s.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT-22)))

        self.btn_start.draw(s)
        self.btn_about.draw(s)

    def handle(self, ev):
        if self.btn_start.clicked(ev): return "app"
        if self.btn_about.clicked(ev): return "about"
        return None


# ── ABOUT SCREEN ──────────────────────────────────────────────────────────────
class AboutScreen:
    def __init__(self, screen):
        self.screen = screen
        self.t = 0.0
        self.fT  = pygame.font.SysFont("georgia",  36, bold=True)
        self.fH  = pygame.font.SysFont("georgia",  16, bold=True)
        self.fB  = pygame.font.SysFont("consolas", 13)
        self.fS  = pygame.font.SysFont("consolas", 11)
        self.btn_back = Btn((WIDTH//2-110, HEIGHT-68, 220, 42),
                            "< BACK TO MENU", self.fB,
                            col=BTN_BASE, hov=BTN_HOV, act=ACCENT_OR, tc=INK, r=10)
        self.scroll = 0
        self.max_scroll = 0

    def update(self, dt):
        self.t += dt
        self.btn_back.update(pygame.mouse.get_pos(), dt)

    def handle(self, ev):
        if self.btn_back.clicked(ev): return "splash"
        if ev.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(self.max_scroll, self.scroll - ev.y*18))
        return None

    def draw(self):
        s = self.screen
        vgrad(s,(0,0,WIDTH,HEIGHT), BG_CREAM, BG_WARM)

        card = pygame.Rect(WIDTH//2-520, 18, 1040, HEIGHT-90)
        soft_shadow(s, card, 16, 6)
        rrect(s, PANEL_CREAM, card, 16, 1, PANEL_LINE)

        clip = pygame.Rect(card.x+10, card.y+10, card.w-20, card.h-20)
        s.set_clip(clip)

        cx = WIDTH//2
        y = card.y + 22 - self.scroll

        title_s = self.fT.render("About This Project", True, ACCENT_OR)
        s.blit(title_s, title_s.get_rect(center=(cx, y+18))); y += 58

        bar_y = y
        for i,col in enumerate(VCOLS[:6]):
            bx = card.x + 30 + i*30
            bh = int(28+12*math.sin(self.t*1.6+i))
            pygame.draw.rect(s,col,(bx,bar_y+14-bh//2,18,bh),border_radius=5)
        y += 50

        def section(heading, items, color=INK):
            nonlocal y
            rrect(s, lerp(color,(255,255,255),0.88),
                  (card.x+20, y, card.w-40, 26), 6)
            ht = self.fH.render(heading, True, color)
            s.blit(ht, (card.x+30, y+4)); y += 32
            for item in items:
                if item.startswith("*"):
                    pygame.draw.circle(s, color, (card.x+36, y+7), 4)
                    lt = self.fB.render(item[1:].strip(), True, INK2)
                else:
                    lt = self.fB.render(item, True, INK2)
                s.blit(lt, (card.x+46, y)); y += 18
            y += 10

        section("What is Graph Coloring?", [
            "* Assign a color to every vertex such that no two adjacent vertices share the same color.",
            "* The chromatic number chi is the minimum colors needed.",
            "* It is a classic NP-hard combinatorial optimization problem.",
        ], ACCENT_OR)

        section("Backtracking Algorithm", [
            "* Assigns colors one vertex at a time, checking for conflicts.",
            "* If a conflict is found it backtracks and tries the next color.",
            "* Guaranteed to find the minimum coloring — can be slow on large graphs.",
            "* Nodes Explored shows how many color-assignments were attempted.",
        ], ACCENT_TL)

        section("Genetic Algorithm", [
            "* Population-based search inspired by biological evolution.",
            "* Each individual = one candidate coloring (chromosome).",
            "* Fitness = number of conflicting edges (goal: reach 0 conflicts).",
            "* Crossover: combine two parents to create a child coloring.",
            "* Mutation: randomly flip a vertex color to escape local optima.",
            "* Elite individuals survive directly into the next generation.",
            "* Use the Fitness Plot button after running GA to see convergence curve.",
        ], ACCENT_PL)

        section("Parameter Guide", [
            "* Pop Size  — Number of candidate colorings per generation.",
            "* Gens      — Maximum number of generations to evolve.",
            "* Mut% x10 — Mutation rate (divide by 10 to get %).",
            "* MaxColors — Upper limit on colors the algorithm is allowed to use.",
            "* StepSpeed — Frames to wait between each animation step.",
        ], ACCENT_OR)

        section("How to Use", [
            "1. Pick a graph from the left panel.",
            "2. Choose an algorithm: Backtracking or Genetic Algo.",
            "3. Adjust parameters with the sliders (GA only).",
            "4. Press PLAY / RUN to start — watch the coloring animate live.",
            "5. After GA run: press Fitness Plot to see the convergence graph.",
            "6. Use Step Once to advance one step at a time manually.",
            "7. Reset clears the coloring so you can run again.",
        ], ACCENT_TL)

        foot = self.fS.render(
            "Graph coloring",
            True, INK3)
        s.blit(foot, foot.get_rect(center=(cx, y+8))); y += 30

        self.max_scroll = max(0, y - (card.bottom - 20) + self.scroll)
        s.set_clip(None)

        if self.max_scroll > 0:
            sh = self.fS.render("scroll to read more  v", True, INK3)
            s.blit(sh, sh.get_rect(center=(cx, card.bottom-14)))

        self.btn_back.draw(s)


# ── GRAPH BUILDER SCREEN ──────────────────────────────────────────────────────
class GraphBuilderScreen:
    def __init__(self, screen):
        self.screen = screen
        self.fT  = pygame.font.SysFont("georgia",  24, bold=True)
        self.fH  = pygame.font.SysFont("georgia",  16, bold=True)
        self.fS  = pygame.font.SysFont("consolas", 12)

        self.nodes = {}
        self.edges = set()
        self.selected_node = -1
        self.max_nodes = 25

        self.btn_save  = Btn((WIDTH//2-150, HEIGHT-60, 140, 40), "Save & Use", self.fH, act=SUCCESS_C, r=8)
        self.btn_undo  = Btn((WIDTH//2+10,  HEIGHT-60,  90, 40), "Undo",       self.fH, act=WARN_C,    r=8)
        self.btn_clear = Btn((WIDTH//2+110, HEIGHT-60,  90, 40), "Clear",      self.fH, act=ERROR_C,   r=8)
        self.btn_back  = Btn((20, 20, 100, 36), "< Back", self.fS, r=8)
        self.history   = []

    def handle(self, ev):
        if self.btn_back.clicked(ev): return "app"
        if self.btn_clear.clicked(ev):
            self.nodes.clear(); self.edges.clear()
            self.selected_node = -1; self.history.clear()
        if self.btn_undo.clicked(ev) and self.history:
            action, data = self.history.pop()
            if action == 'node':
                if data in self.nodes: del self.nodes[data]
            elif action == 'edge':
                if data in self.edges: self.edges.remove(data)
            self.selected_node = -1

        if self.btn_save.clicked(ev):
            if len(self.nodes) > 0:
                name = f"Custom Graph ({len(self.nodes)}v)"
                ix = 1
                while f"{name} #{ix}" in GRAPHS: ix += 1
                name = f"{name} #{ix}"
                old_to_new = {old: new for new, old in enumerate(sorted(self.nodes.keys()))}
                new_edges = []
                for (u, v) in self.edges:
                    if u in old_to_new and v in old_to_new:
                        nu, nv = old_to_new[u], old_to_new[v]
                        if nu > nv: nu, nv = nv, nu
                        new_edges.append((nu, nv))
                new_pos = {old_to_new[old]: pos for old, pos in self.nodes.items()}
                GRAPHS[name] = {
                    "vertices": len(new_pos),
                    "edges": new_edges,
                    "chromatic": "?",
                    "desc": f"User built custom graph. {len(new_pos)} nodes, {len(new_edges)} edges.",
                    "pos": new_pos
                }
                return ("load_custom", name)

        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            m = ev.pos
            if m[1] > HEIGHT - 80 or (m[0] < 150 and m[1] < 60):
                return None
            clicked_node = -1
            for k, (nx, ny) in self.nodes.items():
                if math.hypot(m[0]-nx, m[1]-ny) <= 20:
                    clicked_node = k; break
            if clicked_node != -1:
                if self.selected_node == -1:
                    self.selected_node = clicked_node
                else:
                    if self.selected_node != clicked_node:
                        u, v = self.selected_node, clicked_node
                        if u > v: u, v = v, u
                        edge = (u, v)
                        if edge not in self.edges:
                            self.edges.add(edge)
                            self.history.append(('edge', edge))
                    self.selected_node = -1
            else:
                if len(self.nodes) < self.max_nodes:
                    new_idx = max(self.nodes.keys(), default=-1) + 1
                    self.nodes[new_idx] = m
                    self.history.append(('node', new_idx))
                    self.selected_node = -1
        return None

    def update(self, dt):
        mouse = pygame.mouse.get_pos()
        self.btn_save.update(mouse, dt); self.btn_undo.update(mouse, dt)
        self.btn_clear.update(mouse, dt); self.btn_back.update(mouse, dt)

    def draw(self):
        s = self.screen
        vgrad(s,(0,0,WIDTH,HEIGHT), BG_CREAM, BG_WARM)
        for x in range(0, WIDTH, 40): pygame.draw.line(s, PANEL_LINE, (x,0),(x,HEIGHT),1)
        for y in range(0, HEIGHT, 40): pygame.draw.line(s, PANEL_LINE, (0,y),(WIDTH,y),1)
        title = self.fT.render("Visual Graph Builder", True, INK)
        s.blit(title, title.get_rect(center=(WIDTH//2, 30)))
        inst = self.fS.render("Click empty space to add node. Click two nodes to add an edge.", True, INK3)
        s.blit(inst, inst.get_rect(center=(WIDTH//2, 60)))
        for (u, v) in self.edges:
            if u in self.nodes and v in self.nodes:
                pygame.draw.line(s, EDGE_UNCO, self.nodes[u], self.nodes[v], 3)
        if self.selected_node != -1:
            pygame.draw.line(s, ACCENT_OR, self.nodes[self.selected_node], pygame.mouse.get_pos(), 2)
        for k, (nx, ny) in self.nodes.items():
            color = BTN_HOV if k != self.selected_node else ACCENT_OR
            pygame.draw.circle(s, color, (nx, ny), 20)
            pygame.draw.circle(s, PANEL_LINE, (nx, ny), 20, 2)
            lbl = self.fS.render(str(k), True, INK)
            s.blit(lbl, lbl.get_rect(center=(nx, ny)))
        self.btn_save.draw(s); self.btn_undo.draw(s)
        self.btn_clear.draw(s); self.btn_back.draw(s)


# ── SOLVER APP ────────────────────────────────────────────────────────────────
class SolverApp:
    def __init__(self, screen):
        self.screen = screen
        self.fT  = pygame.font.SysFont("georgia",   18, bold=True)
        self.fH  = pygame.font.SysFont("georgia",   14, bold=True)
        self.fL  = pygame.font.SysFont("consolas",  13, bold=True)
        self.fS  = pygame.font.SysFont("consolas",  11)
        self.fBg = pygame.font.SysFont("georgia",   28, bold=True)
        self.fMd = pygame.font.SysFont("consolas",  13)

        self.graph_names    = list(GRAPHS.keys())
        self.selected_graph = 0
        self.selected_algo  = 0
        self.coloring   = None
        self.step_data  = []
        self.running_step = 0
        self.animating  = False
        self.frame_acc  = 0
        self.result_text  = ""
        self.result_color = SUCCESS_C
        self.metrics = {}
        self.particles = []
        self.node_anim = {}
        self.t = 0.0

        self.ga_fitness_history = []
        self.ga_solved = False
        self.ga_best_fitness = 0
        self.ga_chromatic = -1
        self.ga_time_ms = 0.0

        self._build_graph()
        self._build_ui()

    def _build_graph(self):
        name = self.graph_names[self.selected_graph]
        g = GRAPHS[name]
        self.n = g["vertices"]
        self.edges = g["edges"]
        self.known_chi = g["chromatic"]
        cx = PANEL_W + GRAPH_W//2
        cy = HEIGHT//2 + 30
        self.pos = g["pos"] if "pos" in g else get_layout(name, self.n, cx, cy)
        self.coloring     = [-1]*self.n
        self.step_data    = []
        self.running_step = 0
        self.animating    = False
        self.frame_acc    = 0
        self.result_text  = ""
        self.metrics      = {}
        self.particles    = []
        self.node_anim    = {i: 1.0 for i in range(self.n)}
        self.ga_fitness_history = []

    def _build_ui(self):
        px = 10; bw = PANEL_W-20

        self.list_y = 66
        self.list_h = 222
        self.scroll_y = getattr(self, 'scroll_y', 0)
        self.max_scroll = max(0, len(self.graph_names)*34 - self.list_h)
        self.scroll_y = max(0, min(self.max_scroll, self.scroll_y))

        self.btn_graphs = []
        for i, name in enumerate(self.graph_names):
            short = name if len(name) <= 22 else name[:20]+"..."
            b = Btn((px, self.list_y + i*34 - self.scroll_y, bw, 28), short, self.fS,
                    col=BTN_BASE, hov=BTN_HOV, act=ACCENT_OR, tc=INK, r=7)
            b.is_active = (i == self.selected_graph)
            self.btn_graphs.append(b)

        gy = 298

        self.btn_new_graph = Btn((px, gy, bw//2-3, 28), "+ New Custom", self.fS,
                                 col=(210,230,215), hov=(190,215,200), act=SUCCESS_C, tc=INK, r=7)
        self.btn_del_graph = Btn((px+bw//2+3, gy, bw//2-3, 28), "- Delete", self.fS,
                                 col=(210,215,235), hov=(190,200,230), act=ERROR_C, tc=INK, r=7)
        gy += 40

        self.btn_bt = Btn((px,        gy, bw//2-3, 30), "Backtracking", self.fS,
                          col=BTN_BASE, hov=BTN_HOV, act=ACCENT_TL, tc=INK, r=7)
        self.btn_ga = Btn((px+bw//2+3, gy, bw//2-3, 30), "Genetic Algo", self.fS,
                          col=BTN_BASE, hov=BTN_HOV, act=ACCENT_PL, tc=INK, r=7)
        self.btn_bt.is_active = True

        gy += 46
        self.sl_pop = Slider(px, gy+18, bw, 20, 200,  60, "Pop Size",  self.fS)
        gy += 42
        self.sl_gen = Slider(px, gy+18, bw, 50, 500, 250, "Gens",      self.fS)
        gy += 42
        self.sl_mut = Slider(px, gy+18, bw,  1,  30,   5, "Mut% x10", self.fS)
        gy += 42
        self.sl_col = Slider(px, gy+18, bw,  2,   8,   4, "MaxColors", self.fS)
        gy += 42
        self.sl_spd = Slider(px, gy+18, bw,  1,  20,   1, "StepSpeed", self.fS)

        gy += 42
        self.btn_run   = Btn((px, gy, bw, 38), "PLAY  /  RUN", self.fL,
                             col=(210,225,245), hov=(190,210,240), act=ACCENT_OR, tc=INK, r=11)
        gy += 44
        self.btn_reset = Btn((px,          gy, bw//2-3, 28), "Reset",     self.fS,
                             col=BTN_BASE, hov=BTN_HOV, act=(30,50,120), tc=INK, r=7)
        self.btn_step  = Btn((px+bw//2+3,  gy, bw//2-3, 28), "Step Once", self.fS,
                             col=BTN_BASE, hov=BTN_HOV, act=ACCENT_TL, tc=INK, r=7)

        gy += 34
        self.btn_plot = Btn((px, gy, bw, 28), "Fitness Plot (GA)", self.fS,
                            col=(215,225,245), hov=(195,210,240), act=ACCENT_PL, tc=INK, r=7)

        self.sliders  = [self.sl_pop, self.sl_gen, self.sl_mut, self.sl_col, self.sl_spd]
        self.all_btns = (self.btn_graphs +
                         [self.btn_new_graph, self.btn_del_graph,
                          self.btn_bt, self.btn_ga,
                          self.btn_run, self.btn_reset, self.btn_step, self.btn_plot])

    def handle_events(self, dt):
        mouse = pygame.mouse.get_pos()
        clip_rect = pygame.Rect(0, self.list_y, PANEL_W, self.list_h)

        for i, b in enumerate(self.btn_graphs):
            b.rect.y = self.list_y + i * 34 - self.scroll_y

        for b in self.all_btns:
            if self.max_scroll > 0 and b in self.btn_graphs:
                b.update(mouse if clip_rect.collidepoint(mouse) else (-100,-100), dt)
            else:
                b.update(mouse, dt)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                return "splash"

            if ev.type == pygame.MOUSEWHEEL and self.max_scroll > 0:
                m = pygame.mouse.get_pos()
                if m[0] < PANEL_W and self.list_y <= m[1] <= self.list_y + self.list_h:
                    self.scroll_y = max(0, min(self.max_scroll, self.scroll_y - ev.y*22))

            for sl in self.sliders: sl.handle(ev)

            if self.btn_new_graph.clicked(ev): return "builder"

            if self.btn_del_graph.clicked(ev):
                name = self.graph_names[self.selected_graph]
                if name.startswith("Custom Graph"):
                    del GRAPHS[name]
                    self.graph_names = list(GRAPHS.keys())
                    self.selected_graph = max(0, self.selected_graph - 1)
                    self._build_ui(); self._build_graph()
                break

            for i, b in enumerate(self.btn_graphs):
                if ev.type == pygame.MOUSEBUTTONDOWN and self.max_scroll > 0:
                    if hasattr(ev, 'pos') and not clip_rect.collidepoint(ev.pos):
                        continue
                if b.clicked(ev):
                    self.selected_graph = i
                    for bb in self.btn_graphs: bb.is_active = False
                    b.is_active = True
                    self._build_graph()

            if self.btn_bt.clicked(ev):
                self.selected_algo = 0
                self.btn_bt.is_active = True; self.btn_ga.is_active = False
            if self.btn_ga.clicked(ev):
                self.selected_algo = 1
                self.btn_bt.is_active = False; self.btn_ga.is_active = True

            if self.btn_run.clicked(ev) and not self.animating:
                self._run_algorithm()

            if self.btn_reset.clicked(ev):
                self._build_graph()

            if self.btn_step.clicked(ev):
                if self.step_data:
                    self.animating = False
                    self._apply_one_step()

            if self.btn_plot.clicked(ev):
                if self.ga_fitness_history:
                    return ("ga_plot",
                            self.ga_fitness_history,
                            self.graph_names[self.selected_graph],
                            self.ga_solved,
                            self.ga_best_fitness,
                            self.ga_chromatic,
                            self.ga_time_ms)

        return None

    def _run_algorithm(self):
        self.coloring     = [-1]*self.n
        self.step_data    = []
        self.running_step = 0
        self.metrics      = {}
        self.particles    = []
        self.frame_acc    = 0
        max_k = self.sl_col.value

        if self.selected_algo == 0:
            solver = BacktrackingSolver(self.n, self.edges, max_k)
            solver.run()
            self.step_data = solver.steps
            if solver.solved:
                if self.known_chi == "?":
                    self.known_chi = solver.chromatic
                    GRAPHS[self.graph_names[self.selected_graph]]["chromatic"] = solver.chromatic
                self.result_text  = (f"Solved!  chi = {solver.chromatic}   "
                                     f"nodes={solver.nodes_explored}   "
                                     f"{solver.time_taken*1000:.1f}ms")
                self.result_color = SUCCESS_C
                self.metrics = {"Algorithm": "Backtracking",
                                "chi Found": solver.chromatic,
                                "Known chi": self.known_chi,
                                "Nodes":     solver.nodes_explored,
                                "Time ms":   f"{solver.time_taken*1000:.1f}"}
            else:
                self.result_text  = f"No solution with {max_k} colors!"
                self.result_color = ERROR_C
                self.metrics = {"Algorithm": "Backtracking",
                                "Result":    "No solution",
                                "MaxColors": max_k,
                                "Known chi": self.known_chi}
            self.ga_fitness_history = []

        else:
            solver = GeneticSolver(self.n, self.edges, max_k,
                                   pop_size      = self.sl_pop.value,
                                   generations   = self.sl_gen.value,
                                   mutation_rate = self.sl_mut.value / 100.0)
            solver.run()
            self.step_data = solver.steps

            self.ga_fitness_history = solver.fitness_history
            self.ga_solved       = solver.solved
            self.ga_best_fitness = solver.best_fitness
            self.ga_chromatic    = solver.chromatic
            self.ga_time_ms      = solver.time_taken * 1000.0

            if solver.solved:
                self.result_text  = (f"GA Solved!  chi = {solver.chromatic}   "
                                     f"{solver.time_taken*1000:.1f}ms")
                self.result_color = SUCCESS_C
            else:
                self.result_text  = (f"GA best: {solver.best_fitness} conflicts   "
                                     f"{solver.time_taken*1000:.1f}ms")
                self.result_color = WARN_C
            self.metrics = {"Algorithm": "Genetic",
                            "Gens":      len(solver.steps),
                            "Pop Size":  self.sl_pop.value,
                            "Mut %":     f"{self.sl_mut.value/10:.1f}",
                            "Conflicts": solver.best_fitness,
                            "chi Found": solver.chromatic if solver.solved else "N/A",
                            "Known chi": self.known_chi}

        self.animating    = True
        self.running_step = 0
        self.frame_acc    = 0

    def _apply_one_step(self):
        if self.running_step >= len(self.step_data):
            self.animating = False; return
        step = self.step_data[self.running_step]
        if self.selected_algo == 0:
            col_state, v, forward = step
            prev_c = self.coloring[v]
            self.coloring = list(col_state)
            if forward and self.coloring[v] >= 0 and prev_c != self.coloring[v]:
                self.node_anim[v] = 0.0
                vc = VCOLS[self.coloring[v] % len(VCOLS)]
                px_, py_ = self.pos[v]
                for _ in range(8): self.particles.append(Particle(px_, py_, vc))
        else:
            _, best_col, _, _ = step
            for i in range(self.n):
                if best_col[i] != self.coloring[i]:
                    self.node_anim[i] = 0.0
                    px_, py_ = self.pos[i]
                    self.particles.append(Particle(px_, py_, VCOLS[best_col[i] % len(VCOLS)]))
            self.coloring = list(best_col)
        self.running_step += 1

    def update(self, dt):
        self.t += dt
        self.particles = [p for p in self.particles if p.update()]
        for v in range(self.n):
            self.node_anim[v] += (1.0 - self.node_anim[v]) * min(1, dt*9)
        if self.animating and self.step_data:
            speed = self.sl_spd.value
            self.frame_acc += speed
            while self.frame_acc >= 1 and self.animating:
                self.frame_acc -= 1
                self._apply_one_step()
                if self.running_step >= len(self.step_data):
                    self.animating = False

    def draw_panel(self):
        s = self.screen
        vgrad(s,(0,0,PANEL_W,HEIGHT), PANEL_CREAM, (238,242,252))
        pygame.draw.line(s, PANEL_LINE, (PANEL_W-1,0),(PANEL_W-1,HEIGHT),2)

        rrect(s, lerp(ACCENT_OR,(255,255,255),0.75),(0,0,PANEL_W,42),0)
        pygame.draw.line(s, PANEL_LINE,(0,42),(PANEL_W,42),1)
        t = self.fT.render("GRAPH COLORING SOLVER", True, ACCENT_OR)
        s.blit(t,(PANEL_W//2-t.get_width()//2, 10))

        def sec(text, y):
            lb = self.fS.render(text, True, INK3)
            s.blit(lb,(10, y))

        sec("SELECT GRAPH", 48)

        clip_rect = pygame.Rect(0, self.list_y, PANEL_W, self.list_h)
        s.set_clip(clip_rect)
        for b in self.btn_graphs: b.draw(s)
        s.set_clip(None)

        if self.max_scroll > 0:
            thumb_h = max(20, int(self.list_h*(self.list_h/(self.list_h+self.max_scroll))))
            thumb_y = self.list_y + int((self.scroll_y/self.max_scroll)*(self.list_h-thumb_h))
            pygame.draw.rect(s, PANEL_LINE,(PANEL_W-8,thumb_y,4,thumb_h),border_radius=2)

        self.btn_new_graph.draw(s)
        if self.graph_names[self.selected_graph].startswith("Custom Graph"):
            self.btn_del_graph.draw(s)

        sec("ALGORITHM", self.btn_new_graph.rect.y + 34)
        self.btn_bt.draw(s); self.btn_ga.draw(s)

        sec("PARAMETERS", self.btn_bt.rect.bottom + 10)
        for sl in self.sliders: sl.draw(s)

        self.btn_run.draw(s)
        self.btn_reset.draw(s)
        self.btn_step.draw(s)

        if self.ga_fitness_history:
            self.btn_plot.draw(s)

        if self.metrics:
            my = self.btn_plot.rect.bottom + 8
            sec("METRICS", my); my += 16
            for k, v in self.metrics.items():
                col = SUCCESS_C if "chi" in str(k).lower() else INK
                row = self.fS.render(f"  {k}: {v}", True, col)
                s.blit(row,(10,my)); my+=15

        name = self.graph_names[self.selected_graph]
        desc = GRAPHS[name].get("desc","")
        if desc:
            lines=[]; line=""
            for w in desc.split():
                if len(line)+len(w)>36: lines.append(line.strip()); line=""
                line+=w+" "
            lines.append(line.strip())
            dy = HEIGHT-12-len(lines)*14
            for ln in lines:
                lt=self.fS.render(ln,True,INK3); s.blit(lt,(10,dy)); dy+=14

    def draw_graph(self):
        s = self.screen
        cx0 = PANEL_W
        vgrad(s,(cx0,0,GRAPH_W,HEIGHT), BG_CREAM, BG_WARM)

        random.seed(55)
        for _ in range(120):
            gx = random.randint(cx0, WIDTH-1)
            gy_ = random.randint(0, HEIGHT-1)
            pygame.draw.circle(s, PANEL_LINE,(gx,gy_),1)
        random.seed()

        name = self.graph_names[self.selected_graph]
        title = self.fBg.render(name, True, INK)
        s.blit(title,(cx0+GRAPH_W//2-title.get_width()//2, 12))
        sub = self.fS.render(f"Known chromatic number  chi = {self.known_chi}", True, INK3)
        s.blit(sub, sub.get_rect(center=(cx0+GRAPH_W//2, 50)))

        for u,v in self.edges:
            pu = (int(self.pos[u][0]),int(self.pos[u][1]))
            pv = (int(self.pos[v][0]),int(self.pos[v][1]))
            cu,cv = self.coloring[u], self.coloring[v]
            if cu>=0 and cv>=0:
                ec = lerp(VCOLS[cu%len(VCOLS)], VCOLS[cv%len(VCOLS)], 0.5)
                pygame.draw.line(s, ec, pu, pv, 3)
            else:
                pygame.draw.line(s, EDGE_UNCO, pu, pv, 2)

        nr = 20
        for i in range(self.n):
            px_,py_ = int(self.pos[i][0]), int(self.pos[i][1])
            c = self.coloring[i]
            anim = self.node_anim.get(i,1.0)
            r = int(nr*(0.65+0.35*anim))
            if c >= 0:
                fill = VCOLS[c%len(VCOLS)]
                draw_node_glow(s,(px_,py_),r,fill,int(90*anim))
                sdw = pygame.Surface((r*2+8,r*2+8),pygame.SRCALPHA)
                pygame.draw.circle(sdw,(20,40,80,40),(r+4+2,r+4+3),r+2)
                s.blit(sdw,(px_-r-2,py_-r-1))
                pygame.draw.circle(s, fill,(px_,py_),r)
                rim = lerp(fill,(255,255,255),0.45)
                pygame.draw.circle(s, rim,(px_,py_),r,2)
                hx,hy = px_-r//3, py_-r//3
                hs = pygame.Surface((r,r),pygame.SRCALPHA)
                pygame.draw.circle(hs,(*rim,100),(r//2,r//2),r//2)
                s.blit(hs,(hx-r//2,hy-r//2))
                lbl = self.fS.render(str(i), True, (255,255,255))
            else:
                pulse = 0.4+0.4*math.sin(self.t*2.5+i*0.8)
                dc = lerp((198,210,230),(215,225,242),pulse)
                pygame.draw.circle(s, dc,   (px_,py_),r)
                pygame.draw.circle(s, PANEL_LINE,(px_,py_),r,2)
                lbl = self.fS.render(str(i), True, INK3)
            s.blit(lbl, lbl.get_rect(center=(px_,py_)))

        for p in self.particles: p.draw(s)

        if self.result_text:
            tw = self.fMd.size(self.result_text)[0]
            bx = cx0+GRAPH_W//2-(tw+44)//2; by = HEIGHT-50
            soft_shadow(s,(bx,by,tw+44,32),10,4)
            rrect(s, PANEL_CREAM,(bx,by,tw+44,32),10,1,self.result_color)
            rt = self.fMd.render(self.result_text, True, self.result_color)
            s.blit(rt, rt.get_rect(center=(cx0+GRAPH_W//2, by+16)))

        if self.step_data:
            total = len(self.step_data)
            prog  = self.running_step / max(1,total)
            bw2   = int(GRAPH_W*0.62)
            bx    = cx0+(GRAPH_W-bw2)//2; by = HEIGHT-80
            pygame.draw.rect(s, PANEL_LINE,(bx,by,bw2,8),border_radius=4)
            fw = int(bw2*prog)
            if fw>0: pygame.draw.rect(s, ACCENT_OR,(bx,by,fw,8),border_radius=4)
            pt = self.fS.render(f"Step {self.running_step}/{total}", True, INK3)
            s.blit(pt,(bx+bw2+8,by))
            if self.selected_algo == 0:
                lbl = self.fS.render("Backtracking step", True, ACCENT_TL)
                s.blit(lbl, (bx, by - 16))

        unique = sorted(set(c for c in self.coloring if c>=0))
        if unique:
            lx = cx0+16; ly = HEIGHT-24
            for ci in unique:
                col = VCOLS[ci%len(VCOLS)]
                pygame.draw.circle(s, col,(lx+8,ly+5),8)
                pygame.draw.circle(s,lerp(col,(255,255,255),0.5),(lx+8,ly+5),8,1)
                lt = self.fS.render(f"C{ci+1}", True, INK2)
                s.blit(lt,(lx+20,ly)); lx+=55

    def run_frame(self, dt):
        sig = self.handle_events(dt)
        if sig: return sig
        self.update(dt)
        self.screen.fill(BG_CREAM)
        self.draw_graph()
        self.draw_panel()
        return None


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Graph Coloring Solver - AI Project")
    clock = pygame.time.Clock()

    splash  = SplashScreen(screen)
    about   = AboutScreen(screen)
    app     = SolverApp(screen)
    builder = None
    ga_plot = GAPlotScreen(screen)

    state = "splash"

    while True:
        dt = clock.tick(FPS) / 1000.0

        if state == "splash":
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                sig = splash.handle(ev)
                if sig: state = sig
            splash.update(dt); splash.draw()

        elif state == "about":
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: state = "splash"
                sig = about.handle(ev)
                if sig: state = sig
            about.update(dt); about.draw()

        elif state == "app":
            sig = app.run_frame(dt)
            if isinstance(sig, tuple) and sig[0] == "ga_plot":
                _, hist, gname, solved, bf, chi, tms = sig
                ga_plot.set_data(hist, gname, solved, bf, chi, tms)
                state = "ga_plot"
            elif sig == "builder":
                builder = GraphBuilderScreen(screen)
                state = "builder"
            elif sig:
                state = sig

        elif state == "ga_plot":
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                sig = ga_plot.handle(ev)
                if sig: state = sig
            ga_plot.update(dt); ga_plot.draw()

        elif state == "builder":
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
                sig = builder.handle(ev)
                if isinstance(sig, tuple) and sig[0] == "load_custom":
                    app.graph_names = list(GRAPHS.keys())
                    app.selected_graph = app.graph_names.index(sig[1])
                    app._build_ui(); app._build_graph()
                    state = "app"
                elif sig:
                    state = sig
            builder.update(dt); builder.draw()

        pygame.display.flip()


if __name__ == "__main__":
    main()