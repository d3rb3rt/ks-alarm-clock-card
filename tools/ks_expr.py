"""Expression helpers for card settings of type "entities" (a list of {"entity": "..."}).

The card expressions have no map or split, so a list is read entry by entry up to a fixed maximum.
Every entry is read only when the list has it: an ID from a missing entry must never reach the
subscription, Home Assistant rejects the whole subscription of a card for one invalid ID.
"""


def entry(key, i):
    return "config.%s[%d].entity" % (key, i)


def has(key, i):
    return "len(config.%s ?? []) > %d" % (key, i)


def ids(key, n):
    """Comma separated IDs of the list ("a,b,c"); Home Assistant takes that as entity_id."""
    parts = ["(%s ? %s : '')" % (has(key, 0), entry(key, 0))]
    parts += ["(%s ? ',' + %s : '')" % (has(key, i), entry(key, i)) for i in range(1, n)]
    return " + ".join(parts)


def any_of(key, n, cond):
    """True when cond holds for one entry. cond is a format string with {e} for the entry's ID."""
    return "(" + " || ".join("(%s ? %s : false)" % (has(key, i), cond.format(e=entry(key, i))) for i in range(n)) + ")"
