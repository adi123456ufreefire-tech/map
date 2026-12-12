
"""Brute Force and Rabin-Karp partial-name destination matching."""


def brute_force_search(locations, pattern):
    pattern = str(pattern).casefold()

    if not pattern:
        return []

    matches = []

    for location in locations:
        text = str(location).casefold()
        found = False

        if len(pattern) <= len(text):

            for start in range(len(text) - len(pattern) + 1):

                if text[start:start + len(pattern)] == pattern:
                    found = True
                    break

        if found:
            matches.append(location)

    return matches


def rabin_karp_search(locations, pattern):
    pattern = str(pattern).casefold()

    if not pattern:
        return []

    base = 256
    prime = 101
    pattern_length = len(pattern)

    pattern_hash = 0
    rolling_hash = 0
    highest_power = 1

    for _ in range(pattern_length - 1):
        highest_power = (highest_power * base) % prime

    for character in pattern:
        pattern_hash = (
            base * pattern_hash + ord(character)
        ) % prime

    matches = []

    for location in locations:
        text = str(location).casefold()
        text_length = len(text)

        if pattern_length > text_length:
            continue

        rolling_hash = 0

        for index in range(pattern_length):
            rolling_hash = (
                base * rolling_hash + ord(text[index])
            ) % prime

        found = False

        for start in range(text_length - pattern_length + 1):

            if rolling_hash == pattern_hash:

                if text[start:start + pattern_length] == pattern:
                    found = True
                    break

            if start < text_length - pattern_length:
                rolling_hash = (
                    base * (
                        rolling_hash
                        - ord(text[start]) * highest_power
                    )
                    + ord(text[start + pattern_length])
                ) % prime

        if found:
            matches.append(location)

    return matches
