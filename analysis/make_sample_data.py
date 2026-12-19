"""練習用のサンプル記録データ (sample_records.csv) を作るスクリプト。

アプリの「CSV書き出し（分析用）」と同じ列構成で、架空のプレイヤーの約200日分の記録を生成します。
乱数の種 (seed) を固定しているので、何度実行しても同じデータになります。

    python make_sample_data.py
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

SHORT = {"business": "ビジネス", "comm": "コミュ力", "new": "新体験", "initiative": "自主性",
         "action": "行動力", "challenge": "挑戦", "love": "恋愛"}

# スキルごとの「行動の例 (テキスト, ポイント)」= アプリのプリセットと同じ
PRESETS = {
    "comm": [("会食・ゴルフに顔を出した", 1), ("新しい人に会った", 1), ("現場に出た", 1), ("縁を大切にする行動をした", 1)],
    "new": [("やったことのないことをした", 1), ("誰もやっていないことをした", 2), ("金をかけずに行動した", 1)],
    "initiative": [("自分から提案・企画した", 2), ("頼まれる前に動いた", 1), ("自分で決めて始めた", 1)],
    "action": [("思い立ってすぐ行動した", 1), ("面倒なことを先に片付けた", 1), ("迷わず一歩踏み出した", 1)],
    "challenge": [("リスクを取って挑戦した", 2), ("失敗を恐れず動いた", 1), ("快適圏の外に出た", 1)],
    "love": [("好きな人にアプローチした", 1), ("デートした", 2)],
}

# 1日あたりに記録する確率。(前半, 後半) で、後半はやる気が上がった/下がった想定。
PROB = {
    "comm": (0.30, 0.45), "new": (0.15, 0.25), "initiative": (0.20, 0.20),
    "action": (0.35, 0.50), "challenge": (0.12, 0.22), "love": (0.06, 0.04),
}

START = datetime(2026, 6, 1)
END = datetime(2026, 12, 18)
SWITCH = datetime(2026, 9, 15)  # この日から「後半」

rows = []
day = START
while day <= END:
    weekend = day.weekday() >= 5
    late = day >= SWITCH
    for skill, (p1, p2) in PROB.items():
        p = p2 if late else p1
        if weekend:
            p *= 1.3  # 週末はちょっと活動的
        if random.random() < p:
            text, pts = random.choice(PRESETS[skill])
            t = day + timedelta(hours=random.randint(8, 22), minutes=random.randint(0, 59))
            rows.append([t, skill, text, pts, ""])
    day += timedelta(days=1)

# 恋愛: 一度だけ告白イベント (+5)
rows.append([datetime(2026, 11, 3, 20, 15), "love", "告白した", 5, ""])

# ビジネスは月収(万円)でレベルが決まる特別スキル。月収の登録を数回だけ入れる。
for d, inc in [(datetime(2026, 6, 1, 9), 18), (datetime(2026, 8, 1, 9), 22), (datetime(2026, 10, 1, 9), 25), (datetime(2026, 12, 1, 9), 31)]:
    rows.append([d, "business", f"月収 {inc}万 を登録", "", inc])

rows.sort(key=lambda r: r[0])
with open("sample_records.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["datetime", "ts", "skill_id", "skill_name", "text", "pts", "income_man"])
    for t, skill, text, pts, inc in rows:
        w.writerow([t.strftime("%Y-%m-%d %H:%M:%S"), int(t.timestamp() * 1000), skill, SHORT[skill], text, pts, inc])

print(f"{len(rows)} 行を sample_records.csv に書き出しました")
