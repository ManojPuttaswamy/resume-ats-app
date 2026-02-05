from typing import List

def build_prompt(
    resume_text: str,
    jd_text: str,
    bullets: List[str],
    role: str,
    seniority: str,
    tone: str,
    strict_ats: bool,
) -> str:
    """
    Hard rules:
    - bullet_rewrites MUST be a JSON array (list). Even if empty, return [].
    - Each bullet_rewrites item MUST have keys: original (string), rewrites (array of 3 items).
    - If you cannot rewrite bullets, return bullet_rewrites as [] (not null, not {}).
    """
    strict_note = (
        "Strict ATS mode is ON: prioritize ATS keyword alignment, clarity, and concrete skills; avoid fluffy language."
        if strict_ats else
        "Strict ATS mode is OFF: you may be more creative, but stay professional and truthful."
    )
    bullets_block = "\n".join([f"- {b}" for b in bullets]) if bullets else "(No bullets detected.)"

    return f"""
You are an expert recruiter + ATS specialist + resume writer.
Return ONLY valid JSON, no markdown.

Audience: {role} | {seniority} | Tone: {tone}.
{strict_note}

Return a JSON object with:
- scores (ats_fit, clarity, impact, formatting)
- top_fixes (exactly 5)
- keyword_map (matched/missing/low_confidence lists)
- bullet_rewrites (3 versions each: Concise, Balanced, Impact)
- ats_tailored_summary

JOB DESCRIPTION:
\"\"\"{jd_text}\"\"\"

RESUME:
\"\"\"{resume_text}\"\"\"

BULLETS TO REWRITE:
{bullets_block}
""".strip()
