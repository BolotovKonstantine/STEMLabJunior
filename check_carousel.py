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
assert len(steps) == 77 and sum(counts.values()) == 97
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

# Keep the half bushes against the frames, even on the longer front axle.
for step, part, length, z in [(13, "3737", 10, -40), (15, "3708", 12, 40)]:
    assert position(step, part) == (0, 300, z)
    assert steps[step - 1][0][1][3] == 1
    bushes = sorted(data[:3] for name, data in steps[step] if name == "4265c")
    assert bushes == [(-95, 300, z), (95, 300, z)]
    assert length * 10 - (bushes[1][0] + 5) == (20 if step == 15 else 0)

# 20 LDraw units per Technic pitch. Y increases downwards.
mx, my, mz = position(28, "99455")
ax, ay, az = position(31, "3705")
rx, ry, rz = position(32, "3706")
assert (mx, mz) == (ax, az) and ay + 40 == my + 20
assert rx - ax == 40 and rz == az
assert position(31, "10928") == (ax, ay - 30, az)
assert position(33, "3648b") == (rx, ay - 30, rz)
assert position(32, "4265c") == (rx, ry + 55, rz)
assert position(34, "3713") == (rx, ry - 20, rz)
assert position(35, "32123b") == (rx, ry - 35, rz)
assert position(36, "3648b") == (rx, ry - 50, rz)
assert "57585" not in counts and "6536" not in counts


def point(data, u, v, w):
    # Transform local LDraw coordinates, rounding matrix precision noise.
    return tuple(round(data[i] + sum(a*b for a, b in zip(
        data[3+3*i:6+3*i], (u, v, w))), 2) for i in range(3))


gear = steps[35][0][1]
holes = {point(gear, x, y, 0) for x in (-10, 10) for y in (-10, 10)}
pins = [data for part, data in steps[36] if part == "6558"]
assert {point(pin, -20, 0, 0) for pin in pins} == holes
ends = set()
for level in range(2):
    mounts = set()
    for step in steps[37+level*2:39+level*2]:
        (part, beam), = step
        assert part == "32525"
        mounts.update(point(beam, 0, 0, d) for d in (-100, -80))
        ends.add(point(beam, 0, 20, 100))
    assert mounts == {point(pin, level*20, 0, 0) for pin in pins}
assert len(ends) == 4
for start in (42, 51, 60, 69):
    end = position(start, "15100")
    ends.remove(tuple(round(x, 2) for x in end))
    assert [part for step in steps[start-1:start+8] for part, _ in step] == [
        "15100", "3673", "32316", "15100", "2780", "32523", "4274", "4274", "3022", "3004"]
print("OK: 77 steps, 97 parts, frame pins, axles, four rotor mounts and four seats")
