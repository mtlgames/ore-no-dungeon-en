"""Message sequences: 0x37e60 joins a -1 terminated list of messages into one 1,024-byte arena.
    python -X utf8 tools/sequences.py     every sequence of script IDs with its size"""
import struct

import extract

LISTS, MESSAGES = 0xDE538, 0xDB760  # vaddr: pointers to message lists, 20-byte message records (string at +12)
ARENA, LINES = 1024, 32


def sequences(boot):
    """[[script id, ..]] for each message number the game can request."""
    def word(vaddr):
        return struct.unpack_from("<i", boot, vaddr + 0x80)[0]

    result, pos, first = [], LISTS, word(LISTS)
    while first <= (start := word(pos)) < LISTS:
        ids = []
        while (i := word(start + 4 * len(ids))) != -1:
            ids.append(f"{word(MESSAGES + 20 * i + 12) + 0x80:06X}")
        result.append(ids)
        pos += 4
    return result


def portraits(boot):
    """{script id: portrait number} from the message records (0 = narration or system)."""
    result, pos = {}, MESSAGES
    while (record := struct.unpack_from("<5i", boot, pos + 0x80))[3] > 0xA0000:
        result[f"{record[3] + 0x80:06X}"] = record[2]
        pos += 20
    return result


if __name__ == "__main__":
    for n, ids in enumerate(sequences(extract.originals()[0])):
        print(n, len(ids), *ids)
