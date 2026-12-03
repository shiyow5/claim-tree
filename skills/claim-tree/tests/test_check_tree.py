import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_tree as ct  # noqa: E402

EXAMPLE = (Path(__file__).resolve().parents[1] / "references" / "example.md").read_text(encoding="utf-8")


def test_example_parses_two_claims():
    res = ct.parse(EXAMPLE)
    assert [c.cid for c in res.claims] == ["A1", "A2"]
    assert res.claims[0].evidence == 1 and res.claims[0].premises == 1
    assert res.claims[1].evidence == 1 and res.claims[1].premises == 2


def test_example_counts_added_premises():
    res = ct.parse(EXAMPLE)
    assert res.top_premises == 1 and len(res.top_added) == 1
    assert len(res.claims[0].added) == 1
    assert len(res.claims[1].added) == 1


def test_report_ok_for_example():
    assert ct.report(ct.parse(EXAMPLE)) == 0


def test_claim_without_premise_is_flagged():
    tree = "【答え】x\n│\n└─ A1 主張\n    └─ 根拠：値（節1）\n"
    res = ct.parse(tree)
    assert res.claims[0].premises == 0
    assert ct.report(res) == 1


def test_no_claim_returns_2():
    assert ct.report(ct.parse("【答え】だけ\n")) == 2


def test_sibling_after_claim_is_not_counted_as_child():
    tree = (
        "【答え】x\n│\n"
        "├─ A1 主張\n│   ├─ 根拠：a\n│   └─〔前提〕p\n│\n"
        "└─〔前提〕全体の前提 ※\n"
    )
    res = ct.parse(tree)
    assert res.claims[0].premises == 1
    assert res.top_premises == 1 and len(res.top_added) == 1
