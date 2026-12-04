from app import config

def build_markdown(project: dict, obligations, conflict_list, citation_results, amendment=None) -> str:
    unresolved = [c for c in conflict_list if c["verification"] != "verified"]
    L = ["# LexForge Compliance-Engineering Draft", "", f"> {config.DISCLAIMER}", "",
         "## Executive summary",
         f"{len(obligations)} obligations and {len(conflict_list)} conflicts identified; {len(unresolved)} unresolved.", "",
         "## Product feature analysis", f"**{project.get('product','(unnamed)')}** — {project.get('feature','')}", "",
         "## Legal obligations"]
    L += [f"- [{o['jurisdiction']}] {o['doc_name']} v{o['version']}, {o['section']}: \"{o['quote']}\"" for o in obligations]
    L += ["", "## Conflict matrix", "| ID | Severity | A | B | Resolution | Status |", "|---|---|---|---|---|---|"]
    L += [f"| {c['id']} | {c['severity']} | {c['regulation_a']['doc_name']} {c['regulation_a']['section']} | "
          f"{c['regulation_b']['doc_name']} {c['regulation_b']['section']} | {c['resolution']} | {c['verification']} |"
          for c in conflict_list]
    L += ["", "## Citation validation"] + [f"- doc {r['doc_id']} {r['section']}: {r['status']} ({r['reason']})" for r in citation_results]
    if amendment:
        L += ["", "## Amendment impact", f"Version {amendment['original_version']} → {amendment['new_version']}; "
              f"conflicts {amendment['conflicts_before']} → {amendment['conflicts_after']}."]
    L += ["", "## Unresolved issues"] + ([f"- {c['id']}: {c['title']}" for c in unresolved] or ["- None."])
    L += ["", "## Legal disclaimer", config.DISCLAIMER]
    return "\n".join(L)
