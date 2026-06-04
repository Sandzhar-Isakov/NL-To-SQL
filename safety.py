import re

FORBIDDEN = ["insert", "update", "delete", "drop", "alter",
             "truncate", "create", "grant", "revoke"]


def _strip_comments(sql):
    sql = re.sub(r"--.*", "", sql)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql


def is_safe_select(sql):
    cleaned = _strip_comments(sql).strip().rstrip(";").strip()
    lowered = cleaned.lower()
    if ";" in lowered:
        return False, "Multiple statements are not allowed."
    if not (lowered.startswith("select") or lowered.startswith("with")):
        return False, "Only read-only SELECT queries are allowed."
    for kw in FORBIDDEN:
        if re.search(rf"\b{kw}\b", lowered):
            return False, f"Forbidden keyword detected: '{kw}'."
    return True, "ok"