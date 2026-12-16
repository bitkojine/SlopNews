"""Resolve the two readings of 'live' in speech, without changing captions."""

import re

LIVE = re.compile(r"\blive\b", re.IGNORECASE)
PHONES = {"verb": "lˈɪv", "active": "lˈaɪv"}


def readings(take, number):
    count = len(LIVE.findall(take["text"]))
    values = take.get("live_pronunciations", [])
    if (
        not isinstance(values, list)
        or len(values) != count
        or any(not isinstance(value, str) or value not in PHONES for value in values)
    ):
        raise ValueError(
            f"Take {number}: set live_pronunciations for each spoken 'live' in order "
            "('verb' for inhabit/survive, 'active' for online/on air)."
        )
    return values


def phonemize_live(line, values, tokenizer):
    """Assemble one continuous take, overriding only the marked word."""
    if not values:
        return tokenizer.phonemize(line, "en-us")
    chunks = LIVE.split(line)
    if len(chunks) != len(values) + 1:
        raise ValueError("Narration edits changed the number of 'live' tokens")
    result = []
    for index, chunk in enumerate(chunks):
        if index:
            phone = PHONES[values[index - 1]]
            if tokenizer.known(phone) != phone:
                raise ValueError(f"Narrator cannot encode {phone!r}")
            result.append(phone)
        if chunk.strip():
            result.append(tokenizer.phonemize(chunk, "en-us"))
    return re.sub(r"\s+([.,!?;:])", r"\1", " ".join(result))
