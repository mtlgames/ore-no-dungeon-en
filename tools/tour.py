"""QA tour: every message, item, quest, lesson, riddle, menu and movie, drawn by the game on the original and the English disc.

    python -X utf8 tools/tour.py run [CASE..] [--lang en|jp] [--jobs 2] [--force]   skips cases already run on this disc
    python -X utf8 tools/tour.py sheets          work/qa/tour: English | Japanese contact sheets for the visual QA
    python -X utf8 tools/tour.py index           snapshot sheet coverage for qa_gate before and after text edits
    python -X utf8 tools/tour.py check           phase 8's gate: tour, text coverage and verdicts, all on this disc
    python -X utf8 tools/tour.py work LANG CASE..          one emulator's share (used by run)

Shots go to work/qa/cover/LANG/CASE/NAME.png, the addresses of the strings the game read to log.txt beside them
(textcover.py). How each screen is reached: docs/re/scenes.md. A case takes about a minute.
"""
import argparse
import functools
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat

sys.path[:0] = ['tools', 'tools/debug']
import build
import extract
import pmf
import sequences
import show
import warp
from show import BAR, BASE, PLAYER, POPUP, SCRATCH, SEG

COVER, SHEETS = Path('work/qa/cover'), Path('work/qa/tour')
DISCS = {'en': build.OUTPUT, 'jp': build.ISO}
OK, BACK = '6 circle;44 -', '6 cross;44 -'
TALK, ITEMS = 6, 6      # how many runs share the dialogue and the items


def scripts():
    return {r['id']: r for f in extract.SCRIPT.glob('*.json') for r in json.loads(f.read_text(encoding='utf-8'))}


# cases that start in a scene share one cold boot of this disc to it, saved as a state
SCENE = {'talk': 'elder_house', 'items': 'elder_house', 'alone': 'elder_house', 'monsters': 'elder_house',
         'quests': 'elder_house', 'lessons': 'elder_house', 'popups': 'shop', 'tablets': 'dungeon', 'tags': 'dungeon',
         'loading': 'dungeon', 'pause': 'dungeon', 'town': 'town', 'shop': 'town', 'sell': 'town',
         'elder': 'town', 'storage': 'town', 'own_dungeon': 'town', 'dungeons': 'town', 'save_load': 'town',
         'warnings': 'town', 'sold_out': 'town', 'plates': 'town', 'floors': 'town'}


def scene_of(case):
    return SCENE.get(case.rstrip('0123456789'), 'title')


def state(lang, scene):
    return Path(f'work/states/tour/{lang}_{scene}.ppst')


def boot(lang, scene):
    """Cold boot to SCENE and save it there, unless that was done with this disc."""
    path = state(lang, scene)
    stamp = path.with_suffix('.txt')
    if path.exists() and stamp.exists() and stamp.read_text() == key(lang):
        return
    g = warp.Game(str(DISCS[lang]), str(COVER / lang / f'boot_{scene}'))
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        g.go(scene)
        g.step({'dungeon': '600 -', 'title': '30 -'}.get(scene, '300 -'))
        g.run.save_state(str(path))
    finally:
        g.run.close()
    stamp.write_text(key(lang))


class Tour(show.Show):
    """One emulator that runs many cases, each from the saved state of its scene."""

    def __init__(self, lang):
        if lang == 'en':
            lines = build.STRINGS.read_text(encoding='utf-8').splitlines()
            index = {k: int(v, 16) for k, v in (x.split('\t') for x in lines)}
        else:
            index = show.original_index()
        self.lang, self.rows = lang, scripts()
        super().__init__(str(DISCS[lang]), str(COVER / lang / f'run_{os.getpid()}'), index, str(state(lang, 'title')))

    def begin(self, case):
        self.dir = COVER / self.lang / case
        shutil.rmtree(self.dir, ignore_errors=True)
        self.dir.mkdir(parents=True)
        self.run.out = str(self.dir)
        self.seen = set()
        self.booted = scene_of(case)
        self.load()

    def load(self):
        self.ws.call('game.state.load', path=str(state(self.lang, self.booted).resolve()), wait=True)
        self.sync()

    def go(self, target):
        """From the case's saved scene."""
        if target != self.booted and not self.warp(target):
            raise RuntimeError(f'{target} never became current')

    def fill(self):
        """The most a save can hold: a full name, 999,999,999 gold, level 99, the longest item names everywhere."""
        self.write(PLAYER, ('Ｗ' * 6).encode('cp932') + b'\0')
        for offset, value in ((0x10, 99), (0x14, 8700), (0x28, 500), (0x2C, 500), (0x5C, 999999999)):
            self.write32(PLAYER + offset, value)
        names = sorted((r for r in self.rows.values() if r['box'] == 'item_name' and r['en']),
                       key=lambda r: (-len(r['en']), r['id']))
        items = [(int(r['id'], 16) - 0xC1BCC) // 196 for r in names]
        for place, count in ((0, 20), (1, 30), (2, 3)):     # bag, storage, stock
            for item in items[:count]:
                self.call(0x5064, item, place)

    def message(self, window, number, frames=12):
        super().message(window, number, frames)
        mode = self.read32(window + 0x94)
        if mode in (1, 2):
            self.read_back(window, [f"{struct.unpack_from('<i', self.boot, 0xE1D20 + 0x80 + 20 * number + 12)[0] + 0x80:06X}"])
        elif mode == 3:
            self.read_back(window, [k for k, r in self.rows.items() if r['box'] == 'riddle'], False)
        elif self.read32(BASE + sequences.LISTS) != SCRATCH:
            self.read_back(window, sequences.sequences(self.boot)[number])

    def record(self, window, key, frames=12):
        super().record(window, key, frames)
        self.read_back(window, [key])

    def read_back(self, window, keys, all_=True):
        """Log the strings that the window's own text buffer holds, control codes aside."""
        if self.lang == 'jp':
            return
        text = self.ws.mem(self.read32(window + 0x80), 1024)
        for key in keys:
            raw = self.ws.mem(self.addr(key), 256).split(b'\0')[0]
            parts = [p.strip() for p in re.split(rb'[adefghimnpqsy|?]', raw)]
            if not any(parts) or max(map(len, parts)) > 1 and all(p in text for p in parts):
                self.seen.add(self.addr(key) - BASE)
            elif all_:
                print(f'  {self.dir.name}: {key} is not in the window', flush=True)

    def text(self, frames=1):
        if self.lang == 'en':
            super().text(frames)
        else:
            self.step(f'{frames} -')

    def var(self, letter, text):
        super().var(letter, text)
        if not isinstance(text, bytes):     # drawn through this pointer, which no hook sees
            self.seen.add(self.addr(text) - BASE)

    def shot(self, name):
        """One screen with the strings on it. The hooks run for one drawn frame."""
        self.text()
        self.run.shot(f'{name}.png')

    def finish(self):
        (self.dir / 'log.txt').write_text(''.join(f'TEXT {a:X}\n' for a in sorted(self.seen) if a > 0), newline='\n')

    def longest(self, box):
        """The widest name of a kind, as the script writes it on this disc."""
        text = 'en' if self.lang == 'en' else 'jp'
        return max((r for r in self.rows.values() if r['box'] == box), key=lambda r: (len(r[text] or ''), r['id']))['id']

    def variables(self):
        self.var('i', '0C1C90' if self.lang == 'jp' else self.longest('item_name'))
        self.var('m', self.longest('monster'))
        self.var('s', self.longest('item_name'))
        self.var('d', b'999' if self.lang == 'en' else '９９９'.encode('cp932'))

    def talk(self, window, name, open_):
        """Every page of one message."""
        open_()
        for page in range(self.pages(window)):
            if page:
                self.page(window, page)
            self.shot(f'{name}_{page}')

    def current(self):
        return self.read32(self.read32(warp.MANAGER))


def talk(t, part):
    t.go('elder_house')
    t.step('200 -')
    t.variables()
    lists = sequences.sequences(t.boot)
    for n in range(part, len(lists), TALK):
        if 0xB7 <= n < 0xD6:        # the lessons have their own page (lessons)
            continue
        if any('{s}' in t.rows[i]['jp'] and t.rows[i]['box'] == 'elder_dialogue' for i in lists[n]):
            t.var('s', '0B0DD0')     # a dungeon's name: Demon Palace
        t.talk(BAR, f'{n:03d}', lambda: t.message(BAR, n))


def alone(t):
    """Message records no sequence of the game uses."""
    t.go('elder_house')
    t.step('200 -')
    t.variables()
    used = {i for s in sequences.sequences(t.boot) for i in s}
    for key in sequences.portraits(t.boot):
        if key in t.rows and t.rows[key]['status'] == 'done' and key not in used:
            t.talk(BAR, key, lambda: t.record(BAR, key))


def popups(t, part):
    t.go('shop')
    t.step('200 -')
    t.variables()
    for n in range(1 + part, 110, 2):
        t.talk(POPUP, f'{n:03d}', lambda: t.message(POPUP, n))


def tablets(t):
    """Riddles in the dungeon's tablet popup, monster names in its bar."""
    t.go('dungeon')
    for hp in (0x28, 0x2C):     # the monster in the room keeps hitting
        t.write32(PLAYER + hp, 500)
    t.step('600 -')
    windows = t.dungeon_windows()
    for n in range(60):
        t.message(windows[3], n)
        t.shot(f'riddle_{n:02d}')
    t.call(0x37BD4, windows[3])


def monsters(t):
    t.go('elder_house')
    t.step('200 -')
    t.variables()
    for key in sorted(k for k, r in t.rows.items() if r['box'] == 'monster'):
        t.var('m', key)
        t.record(BAR, '0AC294', frames=8)
        t.shot(key)


def items(t, part):
    """Stock label, both equipment names and the help line of one item per shot."""
    t.go('elder_house')
    t.step('200 -')
    hands = [t.read32(SEG + w + 0x80) for w in (0x5AAB8, 0x5AB50)]
    stock = t.read32(SEG + 0x5A6D8 + 0x8C)
    for item in range(1 + part, 506, ITEMS):
        for hand in hands:
            t.write32(hand, item)
        t.write(stock, struct.pack('<H', item))
        t.text(3)
        t.var('i', f'{0xC1BC8 + 196 * item + 68:06X}')
        t.message(BAR, 11, frames=6)
        t.shot(f'{item:03d}')


def elder(t, state, sub=0, page=0):
    """Put the elder's house into one of its menus."""
    cur = t.current()
    for o, v in ((0x28, state), (0x2C, sub), (0x30, 0), (0x3C, page), (0x40, page), (0x44, 0)):
        t.write32(cur + o, v)
    return cur


def quests(t):
    t.go('elder_house')
    t.step('200 -')
    t.variables()
    cur = elder(t, 6)
    # the list picks eight at random: hand it eight in order just before it reads their titles
    for first in range(1, 61, 8):
        t.until(BASE + show.UPDATE)
        for name, value in (('a0', cur), ('pc', BASE + 0x2C5DC)):
            t.ws.call('cpu.setReg', name=name, value=value)
        t.until(BASE + 0x2C7B8)
        sp = t.ws.call('cpu.getReg', name='sp')['uintValue']
        t.write(sp + 0x20, struct.pack('<8i', *(min(q, 60) for q in range(first, first + 8))))
        t.text(2)
        t.step('20 -')
        t.shot(f'list_{first:02d}')
    for quest in range(1, 61):
        t.write32(PLAYER + 0x2F4, quest)
        t.call(0x40814, SEG + 0x5A828, frames=0)
        t.text(2)
        t.var('g', f'{0xBC6F0 + 356 * quest + 36:06X}')
        t.message(BAR, 0xB5, frames=6)
        t.shot(f'quest_{quest:02d}')


def lessons(t):
    t.go('elder_house')
    t.step('200 -')
    t.message(BAR, 0xB6)
    counts = [7, 3, 3, 4, 5, 4, 4, 1]       # lessons per subject: first sequence of each at 0x2afe8
    cur = elder(t, 3)
    t.call(0x2AE34, cur, frames=0)
    t.text(2)
    t.step('30 -')
    t.shot('subjects')
    for subject, count in enumerate(counts):
        elder(t, 3, 1)
        t.write32(cur + 0x34, subject)      # the cursor, which the list of that subject starts from
        t.call(0x2B1F0, cur, frames=0)
        t.text(2)
        t.step('30 -')
        t.shot(f'subject_{subject}')
        elder(t, 3, 2, 1)
        for lesson in range(count):
            t.write32(cur + 0x48, subject)
            t.write32(cur + 0x34, lesson)
            t.text(2)
            t.step('4 -')
            t.shot(f'lesson_{subject}_{lesson}')


def tags(t):
    """The status page: every tag, then one by one; at level 1 and 99."""
    obj = t.dungeon_windows()[0] - 0x7C268
    for n, mask in enumerate([0xFFF, 0, *(1 << bit for bit in range(12))]):
        t.load()
        if n:
            t.fill()
        t.write32(obj + 0x732DC, 0x50000 | mask & 0x1F)     # five flags, then seven timers
        for k in range(7):
            t.write32(obj + 0x732C0 + 4 * k, 0x02580258 if mask >> 5 + k & 1 else 0)
        t.step(f'6 triangle;60 -;6 down;24 -;{OK}')
        t.shot(f'{n:02d}')


def loading(t):
    load = t.read32(t.read32(warp.MANAGER) + 0x48)
    for k in range(4):
        t.write32(load + 0x24, 1)
        t.write32(load + 0x28, k)
        t.step('4 -')
        t.shot(f'{k}')


def warnings(t):
    """The savedata errors, by the code that the free-space check hands on (0x7c38 picks the text)."""
    for code, key in ((0x383, '08E4C4'), (0x3C1, '08E398'), (0x3C2, '08E424'), (0x3C5, '08E558'), (0x306, '08E604')):
        t.load()
        t.go('save_load')
        t.step('300 -')
        assert t.read32(BASE + 0x7F58) == 0x24A50383
        for at, op in ((0x7F38, 0x10000005), (0x7F04, 0x00002021), (0x7F58, 0x24A50000 | code)):
            t.write32(BASE + at, op)
        t.go('scene18')
        t.write32(t.current() + 0x20, 2)
        t.write32(BASE + 0x7EF4, 0)
        t.step('100 -')
        t.run.shot(f'{key}.png')
        t.seen.add(t.addr(key) - BASE)


def sold_out(t):
    """The shop once every storage upgrade is bought."""
    t.write(PLAYER + 0x2DD, b'\5')
    walk('shop', 'oooooo dddd')(t)


def plates(t):
    """Build My Dungeon: put a Plate down, fill its spots with Materials, take it back."""
    for item in (364, 104, 110, 81, 101, 170, 184, 185, 358):   # two Plates; monsters, traps, element, influence, rule
        t.call(0x5064, item, 0)
    walk('own_dungeon', 'ooooo oo o. l l l l l u u r r d d d l l u u o oo xx x')(t)


def floors(t):
    """The Plate list with every floor range in its first row."""
    ranges = BASE + 0xDE9A0
    t.go('own_dungeon')
    t.step(f'300 -;{OK};60 -')
    for n in range(20):
        t.write32(ranges, t.read32(ranges + 4 * n))
        t.run.press({'circle'})
        t.step('6 circle')
        t.text(4)
        t.step('40 -')
        t.shot(f'{n:02d}')
        t.step(f'{BACK};30 -')


def movie(t, number):
    """A shot in the middle of each caption (script/movie_cues.tsv, 30 frames a second)."""
    cues = [r.split('\t') for r in Path('script/movie_cues.tsv').read_text(encoding='utf-8').splitlines()[1:]]
    t.write32(warp.MOVIE_ID, 0x34050000 | int(number, 16))
    t.step(warp.NEW_GAME)
    at = 0
    for n, middle in enumerate(sorted({(int(c[2]) + int(c[3])) // 2 for c in cues if c[0] == number}) or range(30, 200, 40)):
        t.step(f'{2 * (middle - at)} -')
        at = middle
        t.run.shot(f'{n:02d}.png')


BUTTONS = dict(o='circle', x='cross', t='triangle', s='square', u='up', d='down', l='left', r='right', L='ltrigger',
               R='rtrigger', S='start')


def walk(scene, keys, full=False, wait=300):
    """A shot before the first and after each of KEYS (BUTTONS; '.' waits, a space does nothing)."""
    def case(t):
        if full:
            t.fill()
        t.go(scene)
        t.step(f'{wait} -')
        t.shot('00')
        for n, k in enumerate(keys.replace(' ', '')):
            if k != '.':
                t.run.press({BUTTONS[k]})
                t.step('6 ' + BUTTONS[k])
            t.text(4)
            t.step('20 -')
            t.text(2)
            t.step('148 -' if k == 'o' else '94 -' if k == '.' else '18 -')    # after circle a message types out
            t.shot(f'{n + 1:02d}{k if k != "." else "w"}')
    return case


def dungeons(t):
    t.write32(PLAYER + 0x58, 0xFF)
    walk('dungeon_select', 'ddddddddoo..')(t)


CASES = {
    **{f'talk{i}': (lambda t, i=i: talk(t, i)) for i in range(TALK)},
    **{f'items{i}': (lambda t, i=i: items(t, i)) for i in range(ITEMS)},
    'popups0': lambda t: popups(t, 0), 'popups1': lambda t: popups(t, 1),
    'alone': alone, 'tablets': tablets, 'monsters': monsters, 'quests': quests, 'lessons': lessons, 'dungeons': dungeons,
    'tags': tags, 'loading': loading, 'warnings': warnings, 'sold_out': sold_out, 'plates': plates,
    'floors': floors,
    **{f'movie_{m}': (lambda t, m=m: movie(t, m)) for m in ('8e', '8f', '90', '91', '92', '93')},
    'title': walk('title', 'S.du'),
    'name_entry': walk('name_entry', 'orrrrrorodo.LooRoo..'),
    'town': walk('town', 'rrrrdddlllluuu'),
    'shop': walk('shop', 'oooo dduu ooo ooo xx', True),
    'sell': walk('shop', 'oooo r oooo oo xx dooo', True),
    'elder': walk('elder_house', 'o.' * 11 + 'o.o.x.x.r.o.o.o.x.x.d.o.o.'),
    'storage': walk('storage', 'dddd ooo r ddooo r ddooo xx', True),
    'own_dungeon': walk('own_dungeon', 'oo x do r dr dr dr xx dd o d d d uuu oo xx', True),
    'save_load': walk('save_load', '.o..o..o...x...r.o..o...x....', True),
    'pause': walk('dungeon', 'to rr ddo x x do x do x do dddd o x', True),
}


def work(lang, names):
    """Run NAMES in one emulator; a case that failed gets two more tries in a new one."""
    t, failed, tries = None, [], list(names)
    for name in tries:
        start = time.time()
        try:
            t = t or Tour(lang)
            log = COVER / lang / f'run_{os.getpid()}' / 'ppsspp.log'
            before = log.stat().st_size
            t.begin(name)
            CASES[name](t)
            t.finish()
            with log.open('rb') as f:
                f.seek(before)
                if b'SIGSEGV' in f.read(100000):
                    raise RuntimeError(f'the game faulted, see {log}')
            (t.dir / 'done.txt').write_text(key(lang, name))
            print(f'{lang} {name} ok {time.time() - start:.0f} s', flush=True)
        except Exception as e:
            print(f'{lang} {name} FAILED {e!r}', flush=True)
            (tries if tries.count(name) < 3 else failed).append(name)
            if t:
                t.run.close()
            t = None
    if t:
        t.run.close()
    return failed


@functools.cache
def parts(lang):
    """The program (plain: every signing differs), the textures and each movie of a disc."""
    if lang == 'jp':
        return {}
    files = build.unpack(DISCS[lang])
    pck, movies = bytearray(files[build.PCK]), {}
    for offset, name in pmf.MOVIES.items():
        movies[f'movie_{name}'] = pmf.movie(files[build.PCK], offset)
        pck[offset:offset + len(movies[f'movie_{name}'])] = b''.ljust(len(movies[f'movie_{name}']), b'\0')
    return {'': build.PLAIN.read_bytes() + pck, **movies}


@functools.cache
def key(lang, case=''):
    """What a case showed: its movie, else the program and textures. After editing a case, run it with --force."""
    if lang == 'jp':
        return Path('rom.sha1').read_text().splitlines()[-1].split()[0]
    return hashlib.sha1(parts(lang).get(case) or parts(lang)['']).hexdigest()


SCOPE = Path('work/qa/scope')


@functools.cache
def scoped_key(case):
    """Hash everything except other scenes' in-place lesson and tablet strings.

    Keep code, pointers, fonts, padding outside the slots, relocated data and textures
    in the hash. Never use this shortcut to boot a state or to skip a movie.
    """
    seen = set((COVER / 'en' / case / 'log.txt').read_text().splitlines())
    program = bytearray(parts('en')[''])
    for row, _ in build.script():
        owner = {'riddle': 'tablets', 'tutorial': 'lessons'}.get(row['box'])
        if owner and owner != case:
            start, size = int(row['id'], 16), row['max'] + 1
            if f'TEXT {start - build.engine.BIAS:X}' not in seen:
                program[start:start + size] = bytes(size)
    return hashlib.sha1(program).hexdigest()


def current(lang, name):
    directory = COVER / lang / name
    done = directory / 'done.txt'
    if not done.exists():
        return False
    stamp = done.read_text()
    if stamp == key(lang, name):
        return True
    proof = directory / 'scoped.txt'
    return (lang == 'en' and name in CASES and not name.startswith('movie_') and proof.exists()
            and proof.read_text() == f'{stamp} {scoped_key(name)}')


def index():
    """Map each sheet to the union of the original case logs that supplied its frames."""
    SCOPE.mkdir(parents=True, exist_ok=True)
    rows = list(build.script())
    groups = {}
    for name in CASES:
        if not current('en', name):
            sys.exit(f'Re-tour {name} first')
        directory = COVER / 'en' / name
        log = (directory / 'log.txt').read_text()
        if not name.startswith('movie_') and (directory / 'done.txt').read_text() == key('en', name):
            (directory / 'scoped.txt').write_text(f"{key('en', name)} {scoped_key(name)}")
        group = name if name.startswith('movie_') else name.rstrip('0123456789')
        groups.setdefault(group, []).append(log)
    for sheet in SHEETS.glob('*.png'):
        dest = SCOPE / sheet.stem
        dest.mkdir(exist_ok=True)
        (dest / 'log.txt').write_text(''.join(groups[sheet.stem.rsplit('_', 1)[0]]))
    export = SCOPE / 'english.tsv'
    export.write_text('id\ten\n' + ''.join(f"{r['id']}\t{t}\n" for r, t in rows), encoding='utf-8')
    subprocess.run([sys.executable, '-X', 'utf8', 'tools/skill.py', 'qa_gate.py', 'init',
                    'work/qa/manifest.tsv', SHEETS, '--glob', '*.png', '--build', build.OUTPUT,
                    '--text-src', 'script/riddle.json', 'script/tutorial.json',
                    '--export', export, '--cover', SCOPE, '--strings', build.STRINGS], check=True)


def run(names, langs, jobs, force):
    todo = {}
    for lang in langs:
        (COVER / lang).mkdir(parents=True, exist_ok=True)
        for old in (COVER / lang).glob('run_*'):
            shutil.rmtree(old, ignore_errors=True)
        todo[lang] = [n for n in names if force or not current(lang, n)]
    if 'en' in langs:
        shutil.copyfile(build.STRINGS, COVER / 'en/strings.tsv')
    with ThreadPoolExecutor(jobs) as pool:
        scenes = [(lang, s) for lang in langs if todo[lang] for s in {'title', *map(scene_of, todo[lang])}]
        list(pool.map(lambda job: boot(*job), scenes))
        workers = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, 'work', lang, *todo[lang][n::jobs]])
                   for lang in langs for n in range(jobs) if todo[lang][n::jobs]]
    sys.exit(any([w.wait() for w in workers]))


# the part of the screen a case is about; the rest are whole screens
CROP = {'talk': (0, 222, 480, 272), 'alone': (0, 222, 480, 272), 'monsters': (0, 222, 480, 272), 'popups': (96, 76, 384, 136),
        'tablets': (96, 76, 384, 136), 'quests': (0, 24, 480, 272),'lessons': (96, 24, 384, 200), 'tags': (96, 24, 384, 200),
        'loading': (0, 24, 480, 90)}


def sheets(names=()):
    """English | Japanese rows at 2x, at most 1,700 px high; a screen whose English looks like the one before is left out."""
    if not names:
        shutil.rmtree(SHEETS, ignore_errors=True)
    SHEETS.mkdir(parents=True, exist_ok=True)

    def page(name, n, tiles, columns):
        w, h = tiles[0].size
        sheet = Image.new('RGB', (w * columns + 8 * (columns - 1), -(-len(tiles) // columns) * (h + 6)), (255, 0, 255))
        for i, tile in enumerate(tiles):
            sheet.paste(tile, (i % columns * (w + 8), i // columns * (h + 6)))
        sheet.save(SHEETS / f'{name}_{n:02d}.png')

    total, missing = 0, []
    for name in sorted({n.rstrip('0123456789') if not n.startswith('movie') else n for n in CASES}):
        if names and name not in names:
            continue
        members = [n for n in CASES if n == name or n.rstrip('0123456789') == name]
        shots = sorted((p.name, p) for n in members for p in (COVER / 'en' / n).glob('*.png'))
        tiles, last = [], None
        for shot, path in shots:
            en = Image.open(path).convert('RGB')
            if name == 'items':
                tile = Image.new('RGB', (480, 98))
                tile.paste(en.crop((0, 112, 96, 144)), (0, 0))
                ImageDraw.Draw(tile).text((110, 10), shot[:3], fill='white')
                tile.paste(en.crop((0, 206, 480, 272)), (0, 32))
                tiles.append(tile.resize((960, 196), 0))
                continue
            box = CROP.get(name, (0, 0, 480, 272))
            en = en.crop(box)
            if last and ImageStat.Stat(ImageChops.difference(en, last).convert('L').point(lambda v: 255 * (v > 48))).mean[0] < 0.4:
                continue
            last = en
            tiles.append(en)
            jp = COVER / 'jp' / path.parent.name / shot
            tiles.append(Image.open(jp).convert('RGB').crop(box) if jp.exists() else Image.new('RGB', en.size))
        if name != 'items':
            tiles = [t.resize((t.width * 2, t.height * 2), 0) for t in tiles]
        if not tiles:
            missing.append(name)
            continue
        per = 1700 // (tiles[0].height + 6) * 2
        for n in range(0, len(tiles), per):
            page(name, n // per, tiles[n:n + per], 2)
            total += 1
    print(f'{total} sheets in {SHEETS}')
    if missing:
        sys.exit(f'no shots, run the tour: {missing}')


def check():
    """Phase 8's gate: every case ran on this disc, every string was shown or waived, every sheet has an ok verdict."""
    stale = [n for n in CASES if not current('en', n)]
    if stale:
        sys.exit(f'not run on this disc: {stale}')
    for args in (['textcover.py', str(COVER / 'en'), str(build.STRINGS), '--waive', 'docs/text_unshown.tsv'],
                 ['qa_gate.py', 'check', 'work/qa/manifest.tsv', 'work/qa/verdicts']):
        if subprocess.run([sys.executable, '-X', 'utf8', 'tools/skill.py', *args]).returncode:
            sys.exit(1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['run', 'work', 'sheets', 'index', 'check'])
    ap.add_argument('names', nargs='*')
    ap.add_argument('--lang')
    ap.add_argument('--jobs', type=int, default=2, help='emulators per disc')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'work':
        sys.exit(bool(work(a.names[0], a.names[1:])))
    elif a.cmd == 'run':
        run(a.names or list(CASES), [a.lang] if a.lang else ['en', 'jp'], a.jobs, a.force)
    else:
        {'sheets': lambda: sheets(a.names), 'index': index, 'check': check}[a.cmd]()
