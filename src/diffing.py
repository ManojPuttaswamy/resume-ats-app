import difflib

def diff_html(before: str, after: str) -> str:
    sm = difflib.SequenceMatcher(None, before.split(), after.split())
    parts = []
    before_words = before.split()
    after_words = after.split()

    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            parts.append(" ".join(before_words[i1:i2]))
        elif op == "delete":
            deleted = " ".join(before_words[i1:i2])
            parts.append(f"<span style='background:#ffe6e6;text-decoration:line-through;'>{deleted}</span>")
        elif op == "insert":
            inserted = " ".join(after_words[j1:j2])
            parts.append(f"<span style='background:#e6ffe6;font-weight:600;'>{inserted}</span>")
        elif op == "replace":
            deleted = " ".join(before_words[i1:i2])
            inserted = " ".join(after_words[j1:j2])
            parts.append(f"<span style='background:#ffe6e6;text-decoration:line-through;'>{deleted}</span>")
            parts.append(f"<span style='background:#e6ffe6;font-weight:600;'>{inserted}</span>")

    return "<div style='line-height:1.6'>" + " ".join(parts) + "</div>"
