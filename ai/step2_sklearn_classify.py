"""Step 2: scikit-learn で、同じタスクを「学習」で解く。

ロードマップとの対応: 03 Scikit-learn / 05 教師あり学習・分類・モデル評価 / 07 トークン化

流れ:
1. 文章を数字のベクトルにする(TF-IDF)。
   日本語は単語の区切りにスペースがないので、ここでは「文字n-gram」(1〜3文字のかたまり)を単語の代わりに使う。
   例: 「好きな人」→ 「好き」「きな」「な人」「好きな」「きな人」
2. ロジスティック回帰で「どのスキルか」を学習する。
3. テストデータ(Step 1 と同じ)で正解率を測る。交差検証でもう少し安定した数字も出す。

実行:
    python step2_sklearn_classify.py
    python step2_sklearn_classify.py "初対面の社長とランチした"
"""
import sys

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

from common import RESULTS, SKILL_IDS, load_data, split


def make_model():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3), sublinear_tf=True),
        LogisticRegression(max_iter=2000),
    )


def main() -> None:
    train, test = split()

    skill_model = make_model().fit(train.text, train.skill)
    # ポイントも同じ仕組みで「1/2/3/5 のどれか」を当てる別の分類器にする
    point_model = make_model().fit(train.text, train.points)

    if len(sys.argv) > 1:
        text = sys.argv[1]
        proba = skill_model.predict_proba([text])[0]
        top = sorted(zip(skill_model.classes_, proba), key=lambda x: -x[1])[:3]
        print(f"{top[0][0]}  +{point_model.predict([text])[0]}")
        print("候補: " + ", ".join(f"{s} {p:.0%}" for s, p in top))
        return

    pred_skill = skill_model.predict(test.text)
    pred_points = point_model.predict(test.text)

    out = pd.DataFrame({"text": test.text.values, "true_skill": test.skill.values,
                        "true_points": test.points.values,
                        "pred_skill": pred_skill, "pred_points": pred_points})
    RESULTS.mkdir(exist_ok=True)
    out.to_csv(RESULTS / "sklearn_predictions.csv", index=False)

    print(f"学習 {len(train)}件 / テスト {len(test)}件\n")
    print(f"スキル正解率(テスト): {(out.true_skill == out.pred_skill).mean():.1%}")
    print(f"ポイント一致率(テスト): {(out.true_points == out.pred_points).mean():.1%}")

    # 交差検証: データを5つに分けて「4つで学習→1つで評価」を5回くり返し平均する。
    # データが少ないとテストの分け方で数字がブレるので、こちらの方が信頼しやすい。
    df = load_data()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(make_model(), df.text, df.skill, cv=cv)
    print(f"スキル正解率(5分割交差検証): {scores.mean():.1%} ± {scores.std():.1%}\n")

    print("スキルごとの成績 (precision=当てた中の正しさ, recall=取りこぼしの少なさ):")
    print(classification_report(out.true_skill, out.pred_skill, labels=SKILL_IDS, zero_division=0))

    print("混同行列 (行=正解, 列=予測):")
    cm = pd.DataFrame(confusion_matrix(out.true_skill, out.pred_skill, labels=SKILL_IDS),
                      index=SKILL_IDS, columns=SKILL_IDS)
    print(cm.to_string())

    print("\n間違えた例:")
    for r in out[out.true_skill != out.pred_skill].itertuples():
        print(f"  {r.text}  →  {r.pred_skill}  (正解: {r.true_skill})")
    print(f"\n保存しました: {RESULTS / 'sklearn_predictions.csv'}")


if __name__ == "__main__":
    main()
