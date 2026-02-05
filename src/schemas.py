from typing import Any, Dict, List

REQUIRED_KEYS = ["scores", "top_fixes", "keyword_map", "bullet_rewrites", "ats_tailored_summary"]
REQUIRED_SCORE_KEYS = ["ats_fit", "clarity", "impact", "formatting"]

def normalize_result_schema(obj: Dict[str, Any]) -> Dict[str, Any]:
    # --- scores ---
    if not isinstance(obj.get("scores"), dict):
        obj["scores"] = {k: 0 for k in REQUIRED_SCORE_KEYS}
    else:
        for k in REQUIRED_SCORE_KEYS:
            if k not in obj["scores"]:
                obj["scores"][k] = 0

    # --- keyword_map ---
    km = obj.get("keyword_map")
    if not isinstance(km, dict):
        obj["keyword_map"] = {"matched": [], "missing": [], "low_confidence": []}
    else:
        for k in ["matched", "missing", "low_confidence"]:
            v = km.get(k)
            if v is None:
                km[k] = []
            elif not isinstance(v, list):
                km[k] = [str(v)]

    # --- top_fixes: list[str] -> list[dict] with title/why/how ---
    tf = obj.get("top_fixes")
    fixed_fixes: List[Dict[str, str]] = []
    if isinstance(tf, list):
        for s in tf:
            if isinstance(s, str):
                fixed_fixes.append({
                    "title": s.strip(),
                    "why_it_matters": "Improves ATS alignment and recruiter scanability.",
                    "how_to_fix": "Apply this change directly in the relevant section and re-run the analysis."
                })
            elif isinstance(s, dict):
                fixed_fixes.append({
                    "title": str(s.get("title", "Fix")).strip(),
                    "why_it_matters": str(s.get("why_it_matters", "")).strip(),
                    "how_to_fix": str(s.get("how_to_fix", "")).strip(),
                })
    elif isinstance(tf, str):
        fixed_fixes.append({
            "title": "Fix",
            "why_it_matters": tf.strip(),
            "how_to_fix": "Convert this into a concrete resume change."
        })

    # Ensure exactly 5 items
    while len(fixed_fixes) < 5:
        fixed_fixes.append({"title": "Fix", "why_it_matters": "", "how_to_fix": ""})
    obj["top_fixes"] = fixed_fixes[:5]

    # --- bullet_rewrites: dict{Concise/Balanced/Impact: [strings]} -> list[{original, rewrites:[3 dicts]}] ---
    br = obj.get("bullet_rewrites")
    normalized_br: List[Dict[str, Any]] = []

    # Case you showed: dict with three lists
    if isinstance(br, dict):
        concise = br.get("Concise", []) or []
        balanced = br.get("Balanced", []) or []
        impact = br.get("Impact", []) or []

        # Make same length
        n = max(len(concise), len(balanced), len(impact))
        concise += [""] * (n - len(concise))
        balanced += [""] * (n - len(balanced))
        impact += [""] * (n - len(impact))

        for i in range(n):
            # We don't have the true original bullet from this output format,
            # so we treat Balanced as the "original-like" baseline to keep UI consistent.
            original = balanced[i] or concise[i] or impact[i] or "(missing bullet)"
            normalized_br.append({
                "original": original,
                "rewrites": [
                    {"version_name": "Concise", "rewrite": concise[i], "suggested_metrics": [], "keywords_added": []},
                    {"version_name": "Balanced", "rewrite": balanced[i], "suggested_metrics": [], "keywords_added": []},
                    {"version_name": "Impact", "rewrite": impact[i], "suggested_metrics": [], "keywords_added": []},
                ]
            })

    # If it was already a list, keep it but ensure fields exist
    elif isinstance(br, list):
        for it in br:
            if isinstance(it, dict):
                original = it.get("original", "") or "(missing original bullet)"
                rewrites = it.get("rewrites", [])
                if not isinstance(rewrites, list):
                    rewrites = []
                normalized_br.append({"original": original, "rewrites": rewrites})
            elif isinstance(it, str):
                normalized_br.append({"original": it, "rewrites": []})
    else:
        normalized_br = []

    obj["bullet_rewrites"] = normalized_br

    # --- ats_tailored_summary: string -> dict ---
    ats = obj.get("ats_tailored_summary")
    if isinstance(ats, str):
        obj["ats_tailored_summary"] = {
            "headline": ats.strip(),
            "core_skills_to_emphasize": obj.get("keyword_map", {}).get("matched", [])[:6],
            "projects_or_experience_to_move_up": [],
            "sections_to_add_or_adjust": ["Add measurable impact metrics", "Align Skills section with missing keywords"]
        }
    elif not isinstance(ats, dict):
        obj["ats_tailored_summary"] = {
            "headline": "",
            "core_skills_to_emphasize": [],
            "projects_or_experience_to_move_up": [],
            "sections_to_add_or_adjust": []
        }

    return obj


def validate_result_schema(obj: Dict[str, Any]) -> None:
    for k in REQUIRED_KEYS:
        if k not in obj:
            raise ValueError(f"Missing required key: {k}")

    scores = obj.get("scores", {})
    for k in REQUIRED_SCORE_KEYS:
        if k not in scores:
            raise ValueError(f"Missing score key: {k}")

    if not isinstance(obj["top_fixes"], list) or len(obj["top_fixes"]) != 5:
        raise ValueError("top_fixes must be a list of exactly 5 items")

    km = obj["keyword_map"]
    for k in ["matched", "missing", "low_confidence"]:
        if k not in km or not isinstance(km[k], list):
            raise ValueError(f"keyword_map.{k} must exist and be a list")

    if not isinstance(obj["bullet_rewrites"], list):
        raise ValueError("bullet_rewrites must be a list")
