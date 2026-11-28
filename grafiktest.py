"""Check the plot inputs directly from the transition table, using independent projections."""
import json
from math import isclose
from pathlib import Path
base = Path(__file__).resolve().parent / "belege"
packet = json.loads((base/"ansichten.json").read_bytes())
rows = {"A": (0,0,0,3), "B": (1,3,0,2)}
assert len(packet["source"]) == 16
for view in ("eye","vortex","corridor","thrust"):
    obs = {p["id"]:p for p in packet["observations"][view]}
    assert sorted(obs) == list(range(16))
    for start in range(4):
        state = start
        for step in range(4):
            x,y,z = step-1.5, state-1.5, (start-1.5)/2
            coords = {"eye":(x,y,z), "vortex":(.82*x+.57*z,.32*x-.46*z+.83*y,-.47*x+.69*z+.55*y),
                      "corridor":(1.2*x/(2.6-z),1.2*y/(2.6-z),z), "thrust":(z,y,x)}
            point = obs[4*start+step]
            assert all(isclose(a,point[k],abs_tol=1e-9) for k,a in zip(("x","y","depth"),coords[view]))
            if step < 3:
                state = rows["ABA"[step]][state]
print("16 source IDs in each of four projections checked against the transition table.")
