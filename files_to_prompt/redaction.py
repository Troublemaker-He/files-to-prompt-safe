"""Course extension: redact values of complete single-line assignments."""
import re


BUILTIN_KEYS = frozenset({
    "password", "passwd", "api_key", "token", "access_token", "secret_key",
})
ASSIGNMENT = re.compile(
    r"^(?P<prefix>[ \t]*(?P<name>[A-Za-z_][A-Za-z_0-9]*)[ \t]*=(?!=)[ \t]*)"
    r"(?P<value>[^\r\n]*)",
    re.MULTILINE,
)


def redaction_keys(extra):
    """Make a per-invocation union. User-supplied names are never regexes."""
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) for name in extra):
        raise ValueError("Each key must be an ASCII identifier.")
    return BUILTIN_KEYS.union(name.lower() for name in extra)


def redact_content(content, keys=BUILTIN_KEYS):
    """Mask the entire RHS, including inline comments. Leave other lines intact."""
    def replace(match):
        if match["name"].lower() not in keys:
            return match[0]
        value = match["value"].rstrip(" \t")
        quote = ""
        if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
            quote = value[0]
        return f'{match["prefix"]}{quote}[REDACTED]{quote}'

    # Keep the optional file signature without making it part of the first key.
    if content.startswith("\ufeff"):
        return "\ufeff" + ASSIGNMENT.sub(replace, content[1:])
    return ASSIGNMENT.sub(replace, content)
