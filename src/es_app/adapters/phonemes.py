from __future__ import annotations

import re

from es_app.speech.models import AlignError

# Longest-first IPA digraphs / symbols
_IPA_TOKENS = [
    "tʃ",
    "dʒ",
    "aɪ",
    "aʊ",
    "ɔɪ",
    "eɪ",
    "oʊ",
    "ɪə",
    "eə",
    "ʊə",
    "æ",
    "ɑ",
    "ɒ",
    "ɔ",
    "ə",
    "ɚ",
    "ɝ",
    "ɨ",
    "ɪ",
    "ʊ",
    "ʌ",
    "ɛ",
    "ɜ",
    "ʃ",
    "ʒ",
    "θ",
    "ð",
    "ŋ",
    "ɡ",
    "ʔ",
]

_STRESS = re.compile(r"[ˈˌ'.ˈˌːʰ]")
_BRACKETS = re.compile(r"[/\[\]]")

# Minimal fallbacks when eng_to_ipa unavailable
_WORD_IPA: dict[str, str] = {
    "cat": "kæt",
    "cut": "kʌt",
    "dog": "dɔɡ",
    "abandon": "əbændən",
}


def _tokenize_ipa(ipa: str) -> list[str]:
    s = _BRACKETS.sub("", ipa)
    s = _STRESS.sub("", s).strip().lower()
    s = s.replace("g", "ɡ")
    out: list[str] = []
    i = 0
    while i < len(s):
        if s[i].isspace() or s[i] in "-.":
            i += 1
            continue
        matched = False
        for tok in _IPA_TOKENS:
            if s.startswith(tok, i):
                out.append(tok)
                i += len(tok)
                matched = True
                break
        if matched:
            continue
        out.append(s[i])
        i += 1
    return [p for p in out if p]


def _g2p(word: str) -> list[str]:
    key = word.strip().lower()
    if key in _WORD_IPA:
        return _tokenize_ipa(_WORD_IPA[key])
    try:
        import eng_to_ipa as ipa  # type: ignore

        converted = ipa.convert(key)
        if converted and "*" not in converted:
            return _tokenize_ipa(converted)
    except Exception:  # noqa: BLE001
        pass
    # last resort: letters (weak); still non-empty for scoring path
    return list(re.sub(r"[^a-z]", "", key))


def target_phonemes(word: str, phonetic: str | None) -> list[str]:
    if phonetic and phonetic.strip():
        ph = _tokenize_ipa(phonetic)
        if ph:
            return ph
    ph = _g2p(word)
    if not ph:
        raise ValueError(f"cannot derive phonemes for word={word!r}")
    return ph


def hypothesis_phonemes(hypothesis_text: str) -> list[str]:
    text = (hypothesis_text or "").strip()
    if not text:
        return []
    # take first token as word hypothesis
    first = re.split(r"\s+", text)[0]
    first = re.sub(r"[^A-Za-z']", "", first)
    if not first:
        return []
    return _g2p(first)


def align_phonemes(ref: list[str], hyp: list[str]) -> list[AlignError]:
    n, m = len(ref), len(hyp)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = i
    for j in range(1, m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    errors: list[AlignError] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and ref[i - 1] == hyp[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            errors.append(AlignError(op="sub", ref=ref[i - 1], hyp=hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            errors.append(AlignError(op="del", ref=ref[i - 1], hyp=None))
            i -= 1
        else:
            errors.append(AlignError(op="ins", ref=None, hyp=hyp[j - 1]))
            j -= 1
    errors.reverse()
    return errors


def score_from_alignment(ref: list[str], errors: list[AlignError]) -> float:
    if not ref:
        return 0.0
    return max(0.0, 1.0 - (len(errors) / max(len(ref), 1)))


def feedback_zh(errors: list[AlignError]) -> str:
    if not errors:
        return "音素对齐良好"
    parts: list[str] = []
    for e in errors[:4]:
        if e.op == "sub":
            parts.append(f"音素 /{e.ref}/ 读成了 /{e.hyp}/")
        elif e.op == "del":
            parts.append(f"缺少音素 /{e.ref}/")
        elif e.op == "ins":
            parts.append(f"多读了 /{e.hyp}/")
    return "；".join(parts) if parts else "发音需改进"
