"""Step 1: LLM (Claude API) + プロンプトで、行動の文章を7スキル + ポイントに振り分ける。

ロードマップとの対応: 08 大規模言語モデル(プロンプトエンジニアリング) / 11 関数呼び出し(構造化出力)

ポイント:
- 学習データは使わない(ゼロショット)。スキルの「説明文」だけで分類させる。
- 出力は Pydantic のモデルで型を決める(構造化出力)。自由文をパースする必要がない。
- テストデータは Step 2 と同じもの(common.split)を使う。

実行:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=...         # または `ant auth login`
    python step1_llm_classify.py          # テストデータ全件を分類して results/llm_predictions.csv に保存
    python step1_llm_classify.py "初対面の社長とランチした"   # 1文だけ試す
    python step1_llm_classify.py --show-prompt                  # APIを呼ばずにプロンプトだけ表示
"""
import sys
from typing import Literal

import anthropic
import pandas as pd
from pydantic import BaseModel, Field

from common import POINT_RULES, RESULTS, SKILLS, split

MODEL = "claude-opus-5-5"


class Classification(BaseModel):
    """LLM に返してほしい形。Literal にすると7つ以外のスキル名は返ってこない。"""
    skill: Literal["business", "comm", "new", "initiative", "action", "challenge", "love"]
    points: Literal[1, 2, 3, 5]
    reason: str = Field(description="なぜそのスキルにしたか、日本語で1文")


def build_system_prompt() -> str:
    skill_lines = "\n".join(f"- {sid}: {desc}" for sid, desc in SKILLS.items())
    return f"""あなたは自己成長RPGアプリ「Life Status」の記録係です。
ユーザーが書いた「やったこと」を、次の7スキルのうち最もふさわしい1つに分類し、上昇ポイントを決めてください。

スキル一覧:
{skill_lines}

ポイントの目安: {POINT_RULES}

迷ったときのルール:
- 好きな人・恋人が相手なら love。それ以外の人付き合いは comm。
- 「初めて」「やったことのない」が中心なら new。怖さ・リスク・人前が中心なら challenge。
- 自分から提案・企画・率先なら initiative。すぐやった・先延ばしをやめたなら action。
- お金・売上・副業が目的なら business。"""


def classify(client: anthropic.Anthropic, text: str) -> Classification:
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=1024,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": f"やったこと: {text}"}],
        output_format=Classification,
        # 分類のような単純な作業は effort を low にすると速くて安い
        output_config={"effort": "low"},
        # 安全フィルタで断られたときに、別モデルで自動再試行する設定
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"分類を断られました: {text}")
    return response.parsed_output


def main() -> None:
    if "--show-prompt" in sys.argv:
        print(build_system_prompt())
        return

    client = anthropic.Anthropic()

    if len(sys.argv) > 1:  # 1文だけ試すモード
        c = classify(client, sys.argv[1])
        print(f"{c.skill}  +{c.points}  ({c.reason})")
        return

    _, test = split()
    rows = []
    for i, r in enumerate(test.itertuples(), 1):
        c = classify(client, r.text)
        ok = "○" if c.skill == r.skill else "×"
        print(f"[{i:2}/{len(test)}] {ok} {r.text}  →  {c.skill} +{c.points}  (正解: {r.skill} +{r.points})")
        rows.append({"text": r.text, "true_skill": r.skill, "true_points": r.points,
                     "pred_skill": c.skill, "pred_points": c.points, "reason": c.reason})

    out = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    out.to_csv(RESULTS / "llm_predictions.csv", index=False)
    acc = (out.true_skill == out.pred_skill).mean()
    pacc = (out.true_points == out.pred_points).mean()
    print(f"\nスキル正解率: {acc:.1%}   ポイント一致率: {pacc:.1%}")
    print(f"保存しました: {RESULTS / 'llm_predictions.csv'}")


if __name__ == "__main__":
    main()
