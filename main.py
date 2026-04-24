import sys
import argparse
from src.importer import import_csv, import_json_file
from src.analyzer import count_star_by_category, find_people_by_star, search_shukumei_isouhou, comprehensive_analysis

def main():
    parser = argparse.ArgumentParser(description="命式分析システム")
    subparsers = parser.add_subparsers(dest="command", help="実行するコマンド")

    # インポートコマンド (CSV)
    parser_import = subparsers.add_parser("import", help="CSVからデータを取り込む")
    parser_import.add_argument("csv_file", help="取り込むCSVファイルのパス")

    # 一括登録コマンド (JSONファイル)
    parser_bulk = subparsers.add_parser("import_json", help="JSONファイルを読み込んで一括登録する")
    parser_bulk.add_argument("json_file", help="登録するデータのJSONファイルのパス")

    # 分析コマンド
    parser_analyze = subparsers.add_parser("analyze", help="データを分析する")
    parser_analyze.add_argument("--category", help="集計するカテゴリ (例: 棋士)")
    parser_analyze.add_argument("--star", help="検索する特定の星 (例: 貫索星)")
    parser_analyze.add_argument("--position", default="star_center", help="星の場所 (例: star_center, star_east)")
    parser_analyze.add_argument("--isouhou", help="宿命位相法の検索キーワード (例: 半会)")

    # 総合分析コマンド
    parser_analyze_all = subparsers.add_parser("analyze_all", help="データを網羅的に総合分析する")
    parser_analyze_all.add_argument("--category", required=True, help="集計するカテゴリ (例: 小説家)")

    args = parser.parse_args()

    if args.command == "import":
        import_csv(args.csv_file)
    elif args.command == "import_json":
        import_json_file(args.json_file)
    elif args.command == "analyze":
        if args.category:
            count_star_by_category(args.category, args.position)
        if args.star:
            find_people_by_star(args.star, args.position)
        if args.isouhou:
            search_shukumei_isouhou(args.isouhou)
        
        if not any([args.category, args.star, args.isouhou]):
            print("分析条件を指定してください (--category, --star, --isouhou のいずれか)")
    elif args.command == "analyze_all":
        comprehensive_analysis(args.category)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
