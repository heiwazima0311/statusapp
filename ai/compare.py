"""Step 1 (LLM) と Step 2 (scikit-learn) の結果を、同じテストデータで並べて比べる。

先に step1_llm_classify.py と step2_sklearn_classify.py を実行して results/ に CSV を作っておくこと。
"""
import pandas as pd

from common import RESULTS


def main() -> None:
    llm_path, sk_path = RESULTS / "llm_predictions.csv", RESULTS / "sklearn_predictions.csv"
    if not llm_path.exists():
        print("results/llm_predictions.csv がありません。先に step1_llm_classify.py を実行してください。")
        return
    llm, sk = pd.read_csv(llm_path), pd.read_csv(sk_path)
    m = llm.merge(sk, on=["text", "true_skill", "true_points"], suffixes=("_llm", "_sk"))

    print(f"テスト {len(m)}件")
    print(f"{'':16}{'LLM':>8}{'sklearn':>10}")
    for col, label in [("skill", "スキル正解率"), ("points", "ポイント一致率")]:
        a = (m[f"true_{col}"] == m[f"pred_{col}_llm"]).mean()
        b = (m[f"true_{col}"] == m[f"pred_{col}_sk"]).mean()
        print(f"{label:12}{a:>10.1%}{b:>10.1%}")

    print("\n片方だけ正解した例:")
    for r in m.itertuples():
        l_ok, s_ok = r.pred_skill_llm == r.true_skill, r.pred_skill_sk == r.true_skill
        if l_ok != s_ok:
            who = "LLMだけ正解" if l_ok else "sklearnだけ正解"
            print(f"  [{who}] {r.text} (正解 {r.true_skill} / LLM {r.pred_skill_llm} / sk {r.pred_skill_sk})")


if __name__ == "__main__":
    main()
