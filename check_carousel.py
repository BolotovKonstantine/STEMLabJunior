"""Check the nominal LDraw joints and parts list, not physical tolerances."""
from collections import Counter
from pathlib import Path

models = Path(__file__).parent / "models"
steps = []
for block in (models / "02-carousel.ldr").read_text().split("0 STEP"):
    parts = []
    for line in block.splitlines():
        if line.startswith("1 "):
            fields = line.split()
            assert len(fields) == 15
            parts.append((fields[-1][:-4], tuple(map(float, fields[2:14]))))
    if parts:
        steps.append(parts)

counts = Counter(part for step in steps for part, _ in step)
assert len(steps) == 69 and sum(counts.values()) == 88
expected = Counter({"99455": 1})
for row in (models / "CHECKLIST.md").read_text().splitlines():
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    if len(cells) == 4 and cells[0] and cells[3].isdigit() and int(cells[3]):
        expected[cells[0]] = int(cells[3])
assert counts == expected, (counts - expected, expected - counts)


def position(step, part):
    (data,) = [data for name, data in steps[step - 1] if name == part]
    return data[:3]


# Frame 64179 has through holes at +/-20 on the long sides.
for offset, sign in ((0, -1), (6, 1)):
    bx, by, bz = position(offset + 6, "41239")
    holes = []
    for frame, pins in ((3, 4), (1, 5)):
        x, y, z = position(offset + frame, "64179")
        assert bx == x + sign * 20 and bz == z + 40
        for part, data in steps[offset + pins - 1]:
            px, py, pz = data[:3]
            assert part == "2780" and abs(data[3]) == 1
            assert px == (bx + x) / 2 and pz == bz and abs(py - y) == 20
            holes.append(7 + (py - by) / 20)
    assert holes == [3, 5, 10, 12]

# 20 LDraw units per Technic pitch. Y increases downwards.
mx, my, mz = position(28, "99455")
ax, ay, az = position(31, "3705")
rx, ry, rz = position(32, "3706")
assert (mx, mz) == (ax, az) and ay + 40 == my + 20
assert rx - ax == 40 and rz == az
assert position(31, "10928") == (ax, ay - 30, az)
assert position(33, "3648b") == (rx, ay - 30, rz)
assert position(32, "4265c") == (rx, ry + 55, rz)
assert position(42, "32123b") == (rx, ry - 55, rz)
assert position(35, "57585") == (rx, ry - 40, rz)
assert ay - 40 > ry - 40 + 10
print("OK: 69 steps, 88 parts, frame pins, gear spacing and axle ends")
