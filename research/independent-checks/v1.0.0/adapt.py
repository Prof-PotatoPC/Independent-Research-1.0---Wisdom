"""Build the 9B engine locally with variable attachment count and sampling interval."""

import hashlib
from pathlib import Path

p = Path(__file__).resolve().parent
raw = (p.parents[1] / "conditioning/v1.0.0/engine.py").read_bytes()
assert (
    hashlib.sha256(raw).hexdigest()
    == "b5e6e8cad57b2ecaafb96a3c9e6b8d36a1a3d05fbfada6d382a679629a1ed3a9"
)
s = raw.decode().replace("for j in range(48)", "for j in range(len(area))")
s = (
    s.replace("steps + 1, 48, 7", "steps + 1, len(area), 7")
    .replace("np.zeros(48)", "np.zeros(len(area))")
    .replace("np.ones(48", "np.ones(len(area)")
    .replace("np.full(48,", "np.full(len(area),")
)
s = (
    s.replace("    sensor: float", "    cadence: int = 300\n    sensor: float")
    .replace("    forced_n,\n):", "    forced_n,\n    cadence,\n):")
    .replace("        count\n", "        count, d.cadence\n")
    .replace("t % 300 == 0", "t % cadence == 0")
)
s = s.replace(
    "    b, gc, u, noise = specimen(seed)",
    """    b, gc, u, noise = specimen(seed)
    if len(area)==96:
        gc=gc.repeat(2)
        u=u.repeat(2)
        if d.name.endswith('independent'):
            u[1::2]=np.random.default_rng(seed+400000).random(48)
    assert d.cadence % d.dt == 0""",
).replace("[d.access], 16", "[d.access], len(area)//3")
(p / "adapted.py").write_text(s)
