# Meishiki Analysis System (算命学分析システム)

算命学の命式データを蓄積し、統計的な分析を行うためのシステムです。

## 機能
- **データインポート**: CSVまたはJSON形式からの人物データ登録。
- **命式計算**: `meishiki_calculation` エンジン（sanmei-engine）を使用した自動計算。
- **総合分析**: カテゴリごとの十大主星、十二大従星、天中殺、位相法、干支の出現ランキングと割合の算出。
- **自動レポート生成**: 分析結果を Markdown 形式で `output/` フォルダに出力。

## セットアップ

1. **依存パッケージのインストール**:
   ```bash
   pip install -r requirements.txt
   ```
   ※ 別途 `sanmei` ライブラリ（meishiki_calculation）がインストールされている必要があります。

2. **データベースの初期化**:
   初回実行時に自動的に `database/analysis.db` が作成されます。

## 使い方

### 1. 総合分析の実行
指定したカテゴリ（例: 小説家, 芸人, アイドル）に属する全員を分析します。
```bash
python main.py analyze_all --category 小説家
```

### 2. データのインポート
JSONファイルから一括登録します。
```bash
python main.py import_json data/your_data.json
```

## ディレクトリ構造
- `src/`: ソースコード（DB管理、インポート、分析ロジック）
- `database/`: SQLite データベースファイル（Git管理外）
- `output/`: 生成された分析レポート（Git管理外）
- `main.py`: メインのCLIエントリーポイント
