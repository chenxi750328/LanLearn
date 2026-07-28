from es_app.adapters.phonemes import (
    align_phonemes,
    feedback_zh,
    hypothesis_phonemes,
    score_from_alignment,
    target_phonemes,
)


def test_target_from_ipa_phonetic():
    assert target_phonemes("cat", "/kæt/") == ["k", "æ", "t"]


def test_perfect_align_score_one():
    ref = ["k", "æ", "t"]
    err = align_phonemes(ref, ref)
    assert err == []
    assert score_from_alignment(ref, err) == 1.0
    assert "良好" in feedback_zh(err)


def test_substitution_lowers_score():
    ref = ["k", "æ", "t"]
    err = align_phonemes(ref, ["k", "e", "t"])
    assert any(e.op == "sub" for e in err)
    assert score_from_alignment(ref, err) < 1.0


def test_directionality_same_ref():
    ref = target_phonemes("cat", "/kæt/")
    good = align_phonemes(ref, hypothesis_phonemes("cat"))
    bad = align_phonemes(ref, hypothesis_phonemes("cut"))
    assert score_from_alignment(ref, good) > score_from_alignment(ref, bad)
