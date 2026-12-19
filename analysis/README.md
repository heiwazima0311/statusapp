# 記録データの分析とレベル到達予測

Life Status の記録を Pandas / Matplotlib で分析し、scikit-learn の線形回帰で
「次のマイルストーンまであと何日か」を予測する学習用ノートブックです。

| ファイル | 内容 |
|---|---|
| `level_analysis.ipynb` | 本体のノートブック（日本語の解説つき） |
| `sample_records.csv` | 練習用の架空データ（約200日分） |
| `make_sample_data.py` | サンプルデータを作り直すスクリプト |

## 動かし方

```bash
cd analysis
pip install -r requirements.txt
jupyter notebook level_analysis.ipynb
```

## 自分のデータで試す

1. アプリの「⋯」メニュー →「📊 CSV書き出し（分析用）」で CSV を保存
2. その CSV を `analysis/` に置き、ノートブック先頭の `CSV_PATH` をそのファイル名に変える
3. 上から順に実行
