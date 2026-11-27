"""Build a self-contained HTML explorer of a compiled spec graph.

Usage:  PYTHONPATH=<repo>/src python build_viewer.py <.sdd dir> <out.html> [--fragment] [--label TEXT]
                                                                     [--ignore-verdicts]

Reads the store with the compiler's own loader (so it sees exactly what the checks see), keeps the
judged links and `verifies` links (the 2 800 `uses_term` links are summarised as each node's terms),
and fills `viewer_template.html`. The output is one file with no server and no build step.

Human verdicts are applied as `sddc export` applies them (F7 §4.6): an open conflict whose current,
non-stale verdict is `false` is hidden, with the link it created, and a node left with no open
conflict is shown as ambiguous or validated instead of conflict. `--ignore-verdicts` shows the raw
store. `--label` names the page (tab title and header). `--fragment` omits the <!doctype>/<html>
wrapper (for publishing as an Artifact page).
"""
import argparse
import json
from pathlib import Path

from sdd_compiler.conflicts.adjudicate import verdicts_for
from sdd_compiler.conflicts.records import EFFECTS
from sdd_compiler.store.graph import load_graph

HERE = Path(__file__).parent
#: conflict kind -> the link type the same verdict wrote (contradiction -> conflicts_with, ...)
LINK_OF_KIND = {kind: link for link, kind in EFFECTS.values() if kind}


def dismissed_conflicts(store: Path) -> set[str]:
    """Conflict ids a person judged `false`, where the verdict still matches the record."""
    return {cid for cid, v in verdicts_for(store).items() if v["verdict"] == "false" and not v["stale"]}


def export(store: Path, apply_verdicts: bool = True) -> dict:
    g = load_graph(store)
    dismissed = dismissed_conflicts(store) if apply_verdicts else set()
    dismissed = {cid for cid in dismissed if cid in g.conflicts and g.conflicts[cid]["state"] == "open"}
    struck_links = {(LINK_OF_KIND[g.conflicts[cid]["kind"]], frozenset(g.conflicts[cid]["members"]))
                    for cid in dismissed}
    open_ids = {cid for cid, c in g.conflicts.items() if c["state"] == "open" and cid not in dismissed}
    nodes = []
    for n in sorted(g.nodes.values(), key=lambda n: n["id"]):
        c = n["canonical"]
        nodes.append({
            "id": n["id"], "k": n["kind"], "l": n["layer"], "f": n["family"], "s": n["status"],
            "t": " ".join(n["text"].split()), "file": n["source"]["file"], "ln": n["source"]["lines"][0],
            "h": " › ".join(n["source"]["heading_path"][-2:]),
            "c": [c.get("state"), c.get("trigger"), c.get("scope"), c.get("subject"), c.get("modality"), c.get("response")],
            "q": [q.get("quote") for q in c.get("quantities") or []],
            "terms": [t["term"] for t in n["terms"]], "amb": [a["kind"] for a in n["ambiguity"]],
            "cf": [cid for cid in n["conflict_ids"] if cid not in dismissed],
            "flags": n["flags"], "label": n["label"], "rule": n["family_rule"],
        })
        if dismissed and nodes[-1]["s"] == "conflict" and not any(cid in open_ids for cid in nodes[-1]["cf"]):
            nodes[-1]["s"] = "ambiguous" if nodes[-1]["amb"] else "validated"
    links = {}
    for l in g.links:
        if l["type"] == "uses_term" or (l["type"], frozenset((l["from"], l["to"]))) in struck_links:
            continue
        links[(l["from"], l["type"], l["to"])] = {"a": l["from"], "r": l["type"], "b": l["to"],
                                                  "why": l.get("rationale")}
    conflicts = [{"id": c["id"], "k": c["kind"], "m": c["members"], "why": c["rationale"]}
                 for c in sorted(g.conflicts.values(), key=lambda c: c["id"]) if c["id"] in open_ids]
    terms = {t["id"]: {"n": t["canonical"], "a": t["aliases"], "b": t["broader"]} for t in g.terms.values()}
    meta = json.loads((store / "graph.meta.json").read_text())
    return {"nodes": nodes, "links": list(links.values()), "conflicts": conflicts, "terms": terms,
            "meta": {"compiler": meta.get("compiler_version"), "store": str(store), "dismissed": len(dismissed)}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("store", type=Path, help="the .sdd directory")
    parser.add_argument("out", type=Path, help="the HTML file to write")
    parser.add_argument("--fragment", action="store_true", help="no <!doctype>/<html> wrapper")
    parser.add_argument("--label", default=None, help="a name for the graph: the tab title and the header")
    parser.add_argument("--ignore-verdicts", action="store_true",
                        help="show conflicts judged false too (the raw store)")
    args = parser.parse_args()
    if not (args.store / "graph.meta.json").exists():
        parser.error(f"{args.store} is not a compiled .sdd store (no graph.meta.json)")
    data = export(args.store, apply_verdicts=not args.ignore_verdicts)
    data["meta"]["label"] = args.label or str(args.store)
    data["meta"]["title"] = args.label or "Spec Graph"
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (HERE / "viewer_template.html").read_text(encoding="utf-8").replace("/*__DATA__*/null", payload)
    if not args.fragment:
        page = ("<!doctype html>\n<html lang=\"en\">\n<head><meta charset=\"utf-8\">"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">"
                "</head>\n<body>\n" + page + "\n</body>\n</html>\n")
    args.out.write_text(page, encoding="utf-8")
    print(f"{args.out}: {len(data['nodes'])} nodes, {len(data['links'])} links, "
          f"{len(data['conflicts'])} open conflicts ({data['meta']['dismissed']} judged false, hidden), "
          f"{args.out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
