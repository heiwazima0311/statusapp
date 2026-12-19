"""Step 1 と Step 2 で共通に使うもの: スキルの定義・データの読み込み・学習用/テスト用の分割。

両方のステップで「まったく同じテストデータ」を使うことが、公平な比較のいちばん大事なポイントです。
"""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

HERE = Path(__file__).parent
DATA_CSV = HERE / "data" / "actions.csv"
RESULTS = HERE / "results"

# life-status.html の SKILLS と同じ id。説明はアプリの challenge 文を短くしたもの。
SKILLS = {
    "business":   "ビジネス / お金稼ぎ: 稼ぐ力。副業・販売・営業・契約・価格・収入源づくりなど、お金を生む行動",
    "comm":       "コミュニケーション: 人との縁を大切にする。会食・ゴルフ・交流会・人に会う・相談に乗る・紹介する",
    "new":        "新しいスキル(新体験): 今までやったことのないことをする。初めての体験・誰もやっていないこと・お金をかけない工夫",
    "initiative": "自主性: 指示待ちせず自分から動く。提案・企画・頼まれる前に動く・自分で決めて始める",
    "action":     "行動力: すぐ動く力。考える前に足を出す。「あとで」をなくす・面倒を先に片付ける・即断即決",
    "challenge":  "チャレンジ: リスクを取って挑む。失敗を恐れない・快適圏の外に出る・人前で発表・応募・勝負",
    "love":       "恋愛: 好きな人と付き合うスキル。気になる人へのアプローチ・デート・想いを伝える",
}
SKILL_IDS = list(SKILLS)

# ポイントの目安(アプリのクイック選択に合わせた)。データは Claude が作ったもので、正解は「目安」です。
POINT_RULES = "ふつうの行動=1、大きめの行動=2、かなり大きな一歩=3、人生の節目級(告白・交際開始など)=5"


def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_CSV)


def split(df: pd.DataFrame | None = None, test_size: float = 0.3, seed: int = 42):
    """学習用(train)とテスト用(test)に分ける。

    stratify=skill で、テスト側にも7スキルが同じ割合で入るようにする。
    seed を固定しているので、何度実行しても同じ分け方になる(再現性)。
    """
    if df is None:
        df = load_data()
    return train_test_split(df, test_size=test_size, random_state=seed, stratify=df["skill"])
