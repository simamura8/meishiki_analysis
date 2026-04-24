import sqlite3
import datetime
from pathlib import Path
from collections import Counter
from .db_manager import get_connection

def count_star_by_category(category: str, star_position: str = 'star_center'):
    """指定したカテゴリの人々の、特定の星（十大主星・十二大従星）の分布を集計する
    star_position: star_center, star_north, star_east, junisei_shonen, junisei_chunen, junisei_bannen 等
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    query = f"""
        SELECT m.{star_position}, COUNT(*) as count
        FROM subjects s
        JOIN meishiki_summary m ON s.id = m.subject_id
        WHERE s.category = ?
        GROUP BY m.{star_position}
        ORDER BY count DESC
    """
    cursor.execute(query, (category,))
    results = cursor.fetchall()
    conn.close()
    
    print(f"[{category}] の {star_position} の分布:")
    for row in results:
        star_name = row[star_position] if row[star_position] else "(未設定)"
        print(f"  {star_name}: {row['count']}人")
    print("-" * 30)
    
def find_people_by_star(star_name: str, star_position: str = 'star_center'):
    """特定の星を持つ人を検索する"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = f"""
        SELECT s.name, s.category
        FROM subjects s
        JOIN meishiki_summary m ON s.id = m.subject_id
        WHERE m.{star_position} = ?
    """
    cursor.execute(query, (star_name,))
    results = cursor.fetchall()
    conn.close()
    
    print(f"{star_position} に {star_name} を持つ人:")
    for row in results:
        print(f"  {row['name']} ({row['category']})")
    print("-" * 30)

def search_shukumei_isouhou(isouhou_keyword: str):
    """特定の宿命位相法（半会など）を持つ人を検索する"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT s.name, m.shukumei_isouhou
        FROM subjects s
        JOIN meishiki_summary m ON s.id = m.subject_id
        WHERE m.shukumei_isouhou LIKE ?
    """
    cursor.execute(query, (f"%{isouhou_keyword}%",))
    results = cursor.fetchall()
    conn.close()
    
    print(f"宿命位相法に「{isouhou_keyword}」を持つ人:")
    for row in results:
        print(f"  {row['name']} -> {row['shukumei_isouhou']}")
    print("-" * 30)

def comprehensive_analysis(category: str):
    """
    指定したカテゴリの全メンバーについて、以下の項目を網羅的に集計し、
    出現数と割合（全体におけるパーセンテージ）をランキング化して表示する。
    結果は標準出力に表示すると同時に、output フォルダに保存する。
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT 
            s.name,
            day_pillar, month_pillar, year_pillar,
            star_center, star_north, star_south, star_east, star_west,
            junisei_shonen, junisei_chunen, junisei_bannen,
            seihou_tenchusatsu, shukumei_tenchusatsu, shukumei_isouhou
        FROM subjects s
        JOIN meishiki_summary m ON s.id = m.subject_id
        WHERE s.category = ?
    """
    cursor.execute(query, (category,))
    results = cursor.fetchall()
    conn.close()
    
    total_people = len(results)
    if total_people == 0:
        print(f"[{category}] のデータが見つかりませんでした。")
        return

    # 出力内容を蓄積するリスト
    output_lines = []
    def log(msg=""):
        print(msg)
        output_lines.append(msg)

    log(f"========== 【{category}】 総合分析レポート (対象: {total_people}名) ==========\n")

    # 1. 十大主星
    judai_list = []
    for r in results:
        stars = [r['star_center'], r['star_north'], r['star_south'], r['star_east'], r['star_west']]
        judai_list.extend([s for s in stars if s])
    
    judai_counter = Counter(judai_list)
    judai_total = sum(judai_counter.values())
    
    log(f"■ 十大主星 (1人5つ、合計 {judai_total}個の星)")
    for rank, (star, count) in enumerate(judai_counter.most_common(), 1):
        percent = (count / judai_total) * 100 if judai_total > 0 else 0
        log(f"  {rank}位: {star} ... {count}個 ({percent:.1f}%)")
    log()

    # 2. 十二大従星
    junisei_list = []
    for r in results:
        stars = [r['junisei_shonen'], r['junisei_chunen'], r['junisei_bannen']]
        junisei_list.extend([s for s in stars if s])
        
    junisei_counter = Counter(junisei_list)
    junisei_total = sum(junisei_counter.values())
    
    log(f"■ 十二大従星 (1人3つ、合計 {junisei_total}個の星)")
    for rank, (star, count) in enumerate(junisei_counter.most_common(), 1):
        percent = (count / junisei_total) * 100 if junisei_total > 0 else 0
        log(f"  {rank}位: {star} ... {count}個 ({percent:.1f}%)")
    log()

    # 3. 西方天中殺
    seihou_list = [r['seihou_tenchusatsu'] for r in results if r['seihou_tenchusatsu']]
    seihou_counter = Counter(seihou_list)
    seihou_total = sum(seihou_counter.values())
    
    log(f"■ 西方天中殺")
    for rank, (tenchu, count) in enumerate(seihou_counter.most_common(), 1):
        percent = (count / seihou_total) * 100 if seihou_total > 0 else 0
        log(f"  {rank}位: {tenchu}天中殺 ... {count}人 ({percent:.1f}%)")
    log()

    # 4. 宿命天中殺
    shukumei_t_list = []
    for r in results:
        text = r['shukumei_tenchusatsu']
        if text:
            shukumei_t_list.extend([t.strip() for t in text.split(',') if t.strip()])
    
    shukumei_t_counter = Counter(shukumei_t_list)
    log(f"■ 宿命天中殺 (※対象者 {total_people}名中、何名が持っているかの割合)")
    if not shukumei_t_list:
        log("  該当者なし")
    else:
        for rank, (tenchu, count) in enumerate(shukumei_t_counter.most_common(), 1):
            percent = (count / total_people) * 100
            log(f"  {rank}位: {tenchu} ... {count}人 ({percent:.1f}%)")
    log()

    # 5. 宿命位相法
    isouhou_list = []
    for r in results:
        text = r['shukumei_isouhou']
        if not text:
            continue
        parts = text.split(" / ")
        for part in parts:
            if ":" in part:
                items_str = part.split(":")[1]
                items = [i.strip() for i in items_str.split(',')]
                isouhou_list.extend(items)
            elif "三合会局" in part:
                isouhou_list.append("三合会局")
                
    isouhou_counter = Counter(isouhou_list)
    log(f"■ 宿命位相法 (※対象者 {total_people}名中、何名が持っているかの割合)")
    if not isouhou_list:
        log("  該当者なし")
    else:
        for rank, (iso, count) in enumerate(isouhou_counter.most_common(), 1):
            percent = (count / total_people) * 100
            log(f"  {rank}位: {iso} ... {count}件 ({percent:.1f}%)")
    log()

    # 6. 干支 (日・月・年)
    for kanshi_type, label in [('day_pillar', '日干支'), ('month_pillar', '月干支'), ('year_pillar', '年干支')]:
        k_list = [r[kanshi_type] for r in results if r[kanshi_type]]
        k_counter = Counter(k_list)
        log(f"■ {label} 出現回数ランキング")
        # 上位10件を表示
        for rank, (kanshi, count) in enumerate(k_counter.most_common(10), 1):
            percent = (count / total_people) * 100
            log(f"  {rank}位: {kanshi} ... {count}人 ({percent:.1f}%)")
        log()

    # 7. 分析対象者一覧
    names = sorted([r['name'] for r in results if r['name']])
    log("■ 分析対象者一覧")
    # 5人ずつ並べて表示
    for i in range(0, len(names), 5):
        log("  " + ", ".join(names[i:i+5]))
    log()

    # ファイルに保存
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_dir / f"analysis_{category}_{timestamp}.md"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))
    
    print(f"\n[INFO] 分析結果を {filename} に保存しました。")

if __name__ == "__main__":
    comprehensive_analysis("棋士")
