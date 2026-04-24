import csv
import json
import sqlite3
from pathlib import Path
from sanmei.meishiki import calc_meishiki
from .db_manager import get_connection, init_db

def _parse_isouhou(ni: dict) -> str:
    parts = []
    if ni.get("year_month"): parts.append(f"年月:{','.join(ni['year_month'])}")
    if ni.get("month_day"): parts.append(f"月日:{','.join(ni['month_day'])}")
    if ni.get("year_day"): parts.append(f"年日:{','.join(ni['year_day'])}")
    if ni.get("sangou"): parts.append("三合会局")
    return " / ".join(parts) if parts else ""

def process_record(cursor, name: str, birthday: str, birth_time: str, gender: str, category: str, tags: str) -> bool:
    """1件のレコードを処理してDBに挿入する"""
    birth_str = f"{birthday} {birth_time}"
    # 重複チェック
    cursor.execute("SELECT id FROM subjects WHERE name = ?", (name,))
    if cursor.fetchone():
        print(f"スキップ: {name} は既に登録されています。")
        return False

    try:
        result = calc_meishiki(birth_str, gender)
        meishiki_json = json.dumps(result, ensure_ascii=False)
        
        cursor.execute("""
            INSERT OR IGNORE INTO subjects (name, birthday, birth_time, gender, category, tags, meishiki_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, birthday, birth_time, gender, category, tags, meishiki_json))
        subject_id = cursor.lastrowid
        
        if not subject_id:
            # INSERT OR IGNORE で挿入されなかった場合（一応の安全策）
            return False
        
        dp = f"{result['day_pillar'][0]}{result['day_pillar'][1]}"
        mp = f"{result['month_pillar'][0]}{result['month_pillar'][1]}"
        yp = f"{result['year_pillar'][0]}{result['year_pillar'][1]}"
        
        ys = result.get("yousen", {}).get("judai_shusei", {})
        star_center = ys.get("center", "")
        star_north = ys.get("north", "")
        star_south = ys.get("south", "")
        star_east = ys.get("east", "")
        star_west = ys.get("west", "")
        
        js = result.get("yousen", {}).get("junidai_jusei", {})
        junisei_shonen = js.get("hatsunen", "")
        junisei_chunen = js.get("chuunen", "")
        junisei_bannen = js.get("bannen", "")
        
        tc = result.get("taiun", {}).get("taiun_config", {})
        st = tc.get("seihou_tenchusatsu", ["", ""])
        seihou = f"{st[0]}{st[1]}"
        
        shukumei_t = ",".join(result.get("shukumei_tenchusatsu", []))
        shukumei_i = _parse_isouhou(result.get("natal_isouhou", {}))
        
        taiun_str = json.dumps(result.get("taiun", {}).get("periods", []), ensure_ascii=False)
        nenun_str = json.dumps(result.get("nenun", []), ensure_ascii=False)
        
        cursor.execute("""
            INSERT INTO meishiki_summary (
                subject_id, day_pillar, month_pillar, year_pillar,
                star_center, star_north, star_south, star_east, star_west,
                seihou_tenchusatsu, shukumei_tenchusatsu, shukumei_isouhou,
                junisei_shonen, junisei_chunen, junisei_bannen,
                taiun, nenun
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            subject_id, dp, mp, yp,
            star_center, star_north, star_south, star_east, star_west,
            seihou, shukumei_t, shukumei_i,
            junisei_shonen, junisei_chunen, junisei_bannen,
            taiun_str, nenun_str
        ))
        print(f"  -> {name} の登録完了。")
        return True
    except Exception as e:
        print(f"  -> {name} の処理中にエラーが発生しました: {e}")
        return False

def import_csv(csv_path: str):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    csv_file = Path(csv_path)
    if not csv_file.exists():
        print(f"Error: {csv_path} が見つかりません。")
        return
        
    with open(csv_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("name", "")
            birthday = row.get("birthday", "")
            birth_time = row.get("birth_time", "12:00")
            gender = row.get("gender", "m")
            category = row.get("category", "")
            tags = row.get("tags", "")
            
            if not name or not birthday:
                print(f"スキップ: 必須項目(name, birthday)がありません -> {row}")
                continue
                
            success = process_record(cursor, name, birthday, birth_time, gender, category, tags)
            if success:
                conn.commit()
            else:
                conn.rollback()
                
    conn.close()

def import_json_file(json_path: str):
    """JSONファイルを読み込んで一括登録する"""
    path = Path(json_path)
    if not path.exists():
        print(f"Error: {json_path} が見つかりません。")
        return
    with open(path, "r", encoding="utf-8") as f:
        json_str = f.read()
    import_json_string(json_str)

def import_json_string(json_str: str):
    """JSON形式の文字列（リスト）を受け取って一括登録する"""
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        data = json.loads(json_str)
        if not isinstance(data, list):
            print("エラー: JSONデータはリスト形式である必要があります。")
            return
            
        for row in data:
            name = row.get("name", "")
            birthday = row.get("birthday", "")
            birth_time = row.get("birth_time", "12:00")
            gender = row.get("gender", "m")
            category = row.get("category", "")
            tags = row.get("tags", "")
            
            if not name or not birthday:
                print(f"スキップ: 必須項目がありません -> {row}")
                continue
                
            success = process_record(cursor, name, birthday, birth_time, gender, category, tags)
            if success:
                conn.commit()
            else:
                conn.rollback()
    except json.JSONDecodeError as e:
        print(f"JSONパースエラー: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        import_csv(sys.argv[1])
    else:
        print("Usage: python -m src.importer path/to/data.csv")
