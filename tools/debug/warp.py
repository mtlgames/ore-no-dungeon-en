"""Debug tool: cold boot, then reach any scene, menu or movie (docs/re/scenes.md).
    python -X utf8 tools/debug/warp.py regen [LIST] [--iso I]      every row of tools/debug/scenes.tsv: state + proof shot
    python -X utf8 tools/debug/warp.py go NAME [--iso I]           one row of the list
    python -X utf8 tools/debug/warp.py view ADDR[,ADDR..] [--iso I] strings (BOOT.BIN vaddr, hex) in the dialogue box
LIST columns: name, target, route, end. target is a scene name, or movie:ID (0x8e..0x93). route is psp.py route
syntax ("60 -;6 circle;60 -") played after arrival; end is the scene that must be current after it.
States go to work/states/NAME.ppst, shots to work/qa/warp/NAME.png.
"""
import argparse, base64, os, shutil, struct, sys

sys.path.insert(0, 'tools')
from skill import SKILL
sys.path.append(os.path.join(SKILL, 'scripts'))
import psp

BASE = 0x08804000
MANAGER = BASE + 0x13d624      # global pointer to the emenu object; +0 current scene, +8 requested scene
MOVIE_ID = BASE + 0xb728       # "ori a1, zero, 0x91": the movie the movie scene plays
GREETING_PTR = BASE + 0xdb8c0  # pointer to the elder's greeting, the viewer's dialogue box
TITLE_ROUTE = '1200 -'         # cold boot to "PRESS START"
NEW_GAME = '6 start;200 -;6 circle;100 -'   # title -> はじめから -> movie scene
LIST = 'tools/debug/scenes.tsv'
# manager offset of each scene object
SCENES = {
    'title': 0x0c, 'name_entry': 0x10, 'logo_movie': 0x14, 'scene18': 0x18, 'intro_movie': 0x1c,
    'story_movie': 0x20, 'scene24': 0x24, 'judge_movie': 0x28, 'town': 0x2c, 'dungeon_select': 0x30,
    'storage': 0x34, 'own_dungeon': 0x38, 'elder_house': 0x3c, 'shop': 0x40, 'save_load': 0x44,
    'dungeon': 0x4c, 'boot': 0x50,
}


class Game:
    def __init__(self, iso, out, state=None):
        ms = os.path.abspath(os.path.join(out, 'memstick'))
        shutil.rmtree(ms, ignore_errors=True)
        self.run = psp.Run(psp.find_emu(None), iso, out, state, memstick=ms)
        self.run.ws.s.settimeout(600)
        self.f = 0

    def read32(self, a):
        return struct.unpack('<I', self.run.ws.mem(a, 4))[0]

    def write32(self, a, v):
        self.run.ws.call('memory.write', address=a, base64=base64.b64encode(struct.pack('<I', v)).decode())

    def step(self, route):
        steps = psp.parse_route(route)
        total = sum(n for n, _ in steps)
        for f, _, keys in psp.plan(steps, total, set()):
            self.run.run_to(self.f + f)
            self.run.press(keys)
        self.f += total

    def scene(self):
        m = self.read32(MANAGER)
        cur = self.read32(m)
        return next((k for k, o in SCENES.items() if self.read32(m + o) == cur), '?')

    def warp(self, name, limit=600):
        """Ask the manager for scene NAME and end the current one; True when it became current."""
        m = self.read32(MANAGER)
        target = self.read32(m + SCENES[name])
        for _ in range(limit // 2):
            cur = self.read32(m)
            if cur == target:
                return True
            self.write32(m + 8, target)
            self.write32(cur + 0x18, (self.read32(cur + 0x18) & ~0xff) | 0xff)
            self.step('2 -')
        return False

    def go(self, target):
        """Cold boot to TARGET."""
        if target.startswith('movie:'):
            # played through the title's own New Game: warping out of the title leaves its audio stream open
            self.write32(MOVIE_ID, 0x34050000 | int(target[6:], 16))
            self.step(f'{TITLE_ROUTE};{NEW_GAME}')
            return
        self.step(TITLE_ROUTE)
        if target != 'title' and not self.warp(target):
            raise RuntimeError(f'{target} never became current')


def rows(path):
    for line in open(path, encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            yield line.rstrip('\n').split('\t')


def reach(iso, name, target, route, want):
    """Error text, or None when the row's scene was reached and drew something."""
    out = f'work/qa/warp/{name}'
    g = Game(iso, out)
    try:
        g.go(target)
        g.step(route)
        got = g.scene()
        shot = g.run.shot('shot.png')
        shutil.copyfile(shot, f'work/qa/warp/{name}.png')
        if got != want:
            return f'in {got}, wanted {want}'
        if psp.blank(shot):
            return 'blank screen'
        g.run.save_state(f'work/states/{name}.ppst')
    except RuntimeError as e:
        return str(e)
    finally:
        g.run.close()


def view(iso, addrs):
    g = Game(iso, 'work/qa/view')
    try:
        g.step(TITLE_ROUTE)
        for a in addrs:
            g.warp('town')
            g.step('60 -')
            g.write32(GREETING_PTR, BASE + int(a, 16))
            if not g.warp('elder_house'):
                sys.exit('elder_house never became current')
            g.step('200 -')
            print(g.run.shot(f'{a}.png'))
    finally:
        g.run.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['regen', 'go', 'view'])
    ap.add_argument('arg', nargs='?')
    ap.add_argument('--iso', default='rom/Ore no Dungeon.iso')
    a = ap.parse_args()
    if a.cmd == 'view':
        return view(a.iso, a.arg.split(','))
    todo = list(rows((a.arg if a.cmd == 'regen' else None) or LIST))
    if a.cmd == 'go':
        todo = [r for r in todo if r[0] == a.arg] or sys.exit(f'no row {a.arg} in {LIST}')
    failed = []
    for r in todo:
        err = reach(a.iso, *r)
        print(r[0], err or 'ok', flush=True)
        failed += [r[0]] if err else []
    sys.exit(f'FAILED {len(failed)}/{len(todo)}: {", ".join(failed)}' if failed else 0)


if __name__ == '__main__':
    main()
