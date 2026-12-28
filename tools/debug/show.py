"""Draw any text through the game's own windows by calling the game's functions from a breakpoint (docs/re/scenes.md).
Used by tools/tour.py; works the same on the original and the English disc."""
import json
import struct
import sys

sys.path[:0] = ['tools', 'tools/debug']
import extract
import sequences
import warp

BASE, SEG = warp.BASE, warp.BASE + 0xE58C0      # code and data; .bss offsets in the disassembly are SEG-relative
MESSAGE, UPDATE = 0x37E60, 0x387B0              # open(window, number, flags); per-frame update(window)
BAR, POPUP = SEG + 0x5A2B0, SEG + 0x5A3D8       # bottom bar (mode 0) and blue popup (mode 1), live in every scene
VARS = SEG + 0x5A590                            # substitution table: 32-byte text objects, string pointer first
SLOTS = dict(p=0, y=1, i=2, m=3, s=4, d=5, f=6, a=7, g=8)
PLAYER = SEG + 0x57D68                          # save data in memory: name, +44 dungeon, +2f4 quest, +2fc cleared bits
SCRATCH = BASE + 0xBC6F0 - 0x80 + 100           # request text of quest 0 ("no quest"), 256 bytes nothing else shows
# where a string's address is in a register: message parser, text draw, strcpy source, strcat source
TEXT_HOOKS = {0x381B4: 'a1', 0x2D2E8: 's1', 0x7D4A4: 'a1', 0x7D414: 'a1',
              # PPSSPP skips the breakpoint it resumes from until its clock ticks, and a second call comes sooner: stop at
              # the function's exit in between
              0x2D4F8: None, 0x7D4E0: None, 0x7D468: None}


class Show(warp.Game):
    def __init__(self, iso, out, index, state=None):
        super().__init__(iso, out, state)
        self.index = index      # {script id: vaddr}
        self.ws = self.run.ws
        self.seen = set()
        self.boot = extract.originals()[0]

    def addr(self, key):
        return BASE + self.index.get(key, int(key, 16) - 0x80)

    def write(self, address, data):
        warp.base64  # same encoding as Game.write32
        self.ws.call('memory.write', address=address, base64=warp.base64.b64encode(data).decode())

    def sync(self):
        """step() counts frames from boot; catch up after running by the clock."""
        self.f = self.run.frame() + 1

    def go_on(self, target):
        """Run to TARGET microseconds or a breakpoint; the CPU's status there. The stop we hear of may be an older one."""
        self.ws.events.clear()
        self.ws.call('cpu.runUntilTime', us=target)
        self.run.wait_stop(target)
        while not (st := self.ws.call('cpu.status'))['stepping']:
            self.run.wait_stop(target)
        return st

    def until(self, address, limit=120):
        """Run to the breakpoint ADDRESS and stop on it."""
        self.ws.call('cpu.breakpoint.add', address=address, enabled=True)
        try:
            for _ in range(limit):
                target = self.ws.call('cpu.status')['us'] + 16667
                if self.go_on(target)['pc'] == address:
                    return
            raise RuntimeError(f'{address:#x} never ran')
        finally:
            self.ws.call('cpu.breakpoint.remove', address=address)

    def call(self, function, *args, frames=1):
        """Run FUNCTION(args) in the game thread in place of one window update, then FRAMES frames. With 0 it has yet to
        run: text() next logs what it reads."""
        self.until(BASE + UPDATE)
        for name, value in [*zip(('a0', 'a1', 'a2', 'a3'), args), ('pc', BASE + function)]:
            self.ws.call('cpu.setReg', name=name, value=value & 0xFFFFFFFF)
        if frames:
            self.sync()
            self.step(f'{frames} -')

    def var(self, letter, text):
        """TEXT is a script id, or bytes for a literal."""
        if isinstance(text, bytes):
            assert len(text) < 32
            at = SCRATCH + 0x20 * (1 + SLOTS[letter] % 6)
            self.write(at, text + b'\0')
        else:
            at = self.addr(text)
        self.write32(VARS + 32 * SLOTS[letter], at)

    def dungeon_windows(self):
        """{mode: address} of the dungeon scene's own windows: bar (0), popup (1) and tablet (3), found by their layout."""
        ram = self.ws.mem(0x08800000, 0x1800000)
        at = -1
        while (at := ram.find(struct.pack('<ii', 3, 2), at + 1)) >= 0:
            tablet = at - 0x94
            modes = [struct.unpack_from('<ii', ram, tablet - back + 0x94) for back in (0x3E4, 0x128)]
            if at % 4 == 0 and modes == [(0, 2), (1, 2)]:
                return {0: 0x08800000 + tablet - 0x3E4, 1: 0x08800000 + tablet - 0x128, 3: 0x08800000 + tablet}
        raise RuntimeError('no dungeon windows in memory')

    def message(self, window, number, frames=12):
        # a wrong window makes the guest fault every frame and PPSSPP log it without end
        if self.read32(window + 0x94) > 3 or not 0x08800000 <= self.read32(window + 0x80) < 0x0A000000:
            raise ValueError(f'{window:#x} is not a message window')
        self.call(MESSAGE, window, number, 2, frames=frames)

    def record(self, window, key, frames=12):
        """A message record by script ID, for the ones no sequence uses."""
        for i in range((sequences.LISTS - sequences.MESSAGES) // 20):
            if struct.unpack_from('<i', self.boot, sequences.MESSAGES + 0x80 + 20 * i + 12)[0] + 0x80 == int(key, 16):
                break
        else:
            raise KeyError(key)
        self.write(SCRATCH, struct.pack('<ii', i, -1))
        old = self.read32(BASE + sequences.LISTS)
        self.write32(BASE + sequences.LISTS, SCRATCH)
        self.message(window, 0, frames)
        self.write32(BASE + sequences.LISTS, old)

    def pages(self, window):
        lines, rows = self.read32(window + 0xBC), self.read32(window + 0x98)
        return max(1, -(-lines // rows))

    def page(self, window, n):
        """Turn to page N the way the update does, without a button the scene would also see."""
        self.write32(window + 0xB8, n * self.read32(window + 0x98))
        self.call(0x37884, window)
        self.call(0x37758, window, frames=6)

    def text(self, frames=1):
        """Log the address of every string the game reads for FRAMES frames."""
        for a in TEXT_HOOKS:
            self.ws.call('cpu.breakpoint.add', address=BASE + a, enabled=True)
        target = self.ws.call('cpu.status')['us'] + round(16667 * frames)
        while True:
            st = self.go_on(target)
            reg = TEXT_HOOKS.get(st['pc'] - BASE)
            if reg:
                self.seen.add(self.ws.call('cpu.getReg', name=reg)['uintValue'] - BASE)
            # when the time runs out on a hook, another run would stop there again
            if st['us'] >= target - 100 or st['pc'] - BASE not in TEXT_HOOKS:
                break
        for a in TEXT_HOOKS:
            self.ws.call('cpu.breakpoint.remove', address=BASE + a)
        self.sync()


def original_index():
    """{id: vaddr} on the untouched disc."""
    return {r['id']: int(r['id'], 16) - 0x80 for f in extract.SCRIPT.glob('*.json')
            for r in json.loads(f.read_text(encoding='utf-8')) if not r['id'].startswith('SFO')}
