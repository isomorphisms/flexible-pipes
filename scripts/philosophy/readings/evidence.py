"""Locate a reviewed span inside one physical page. Never infer a role from a match."""
import bisect
from sources import extract, normalize, location, require


class Evidence:
    def __init__(self, data):
        self.pages = []
        for mode, text in extract(data).items():
            for page, body in enumerate(text.split('\f'), 1):
                stream, offsets, numbers = [], [], []
                length = 0
                for number, line in enumerate(body.splitlines(), 1):
                    token = normalize(line)
                    if token:
                        offsets.append(length)
                        numbers.append(number)
                        stream.append(token)
                        length += len(token)
                self.pages.append((mode, page, ''.join(stream), offsets, numbers))

    def locate(self, anchor, hint=''):
        target = normalize(anchor)
        require(target, 'empty evidence')
        options = []
        for mode, page, text, offsets, numbers in self.pages:
            pos = text.find(target)
            while pos >= 0:
                idx = bisect.bisect_right(offsets, pos) - 1
                end = bisect.bisect_right(offsets, pos + len(target) - 1) - 1
                ref = location(mode, page, numbers[idx])
                if end != idx:
                    ref += '–' + str(numbers[end])
                # Prefer a dated occurrence when the same title recurs.
                adjacent = text[max(0, pos - 65):pos + len(target) + 50]
                score = int(bool(hint) and normalize(hint) in adjacent)
                options.append((score, ref))
                pos = text.find(target, pos + len(target))
        require(options, f'cannot locate {anchor!r}')
        return max(options, key=lambda choice: choice[0])[1]
