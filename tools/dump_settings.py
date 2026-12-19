"""Render the R/TACH app's bundled settings table (assets/R.json + Category.json) as markdown."""
import json, sys
r = json.load(open(sys.argv[1]))['radar_settings']
cats = json.load(open(sys.argv[2]))
by_w = {s['write_index']: s for s in r}
seen = set()
out = ["# Uniden R-series settings map (from R/TACH 1.0.14 assets/R.json)", "",
       "Write: `BTreqSETC:<write_idx>=<value>` on the command characteristic. "
       "Read: byte `settings_blob[read_idx]` (uint16 big-endian at read_idx..+1 when bytes=2); 0xFF = not supported/not connected. "
       "`value` is the index into the values list, except 2-byte frequency settings, which are MHz integers within [min,max] GHz. One-shot actions with a single value (`Yes`: factory reset 96, delete-all 97-99) are sent as `=1`.", ""]
def row(s):
    vals = s['values']; v = ", ".join(f"{i}={x}" for i, x in enumerate(vals)) if s['byte_value'] == 1 else f"MHz, range {vals[0]}–{vals[1]} GHz"
    extra = f" — alt values for {s['conflict_radars']}: {s.get('conflict_values')}" if s.get('conflict_radars') else ""
    return f"| {s['write_index']} | {s['read_index']} | {s['byte_value']} | {s['item']} | {s.get('mode','')} | {v}{extra} |"
for c in cats:
    out += [f"## {c['category']}", "", "| write_idx | read_idx | bytes | item | mode | values |", "|---|---|---|---|---|---|"]
    for i in c['items']:
        if i in by_w: out.append(row(by_w[i])); seen.add(i)
    out.append("")
rest = [s for s in r if s['write_index'] not in seen]
if rest:
    out += ["## Not in any menu category", "", "| write_idx | read_idx | bytes | item | mode | values |", "|---|---|---|---|---|---|"]
    out += [row(s) for s in sorted(rest, key=lambda s: s['write_index'])]
print("\n".join(out))
