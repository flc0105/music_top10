import os

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB_PATH = 'music.db'


# 初始化数据库 - 修正表结构
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 创建记录表 - 使用text类型存储JSON
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS top10_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT NOT NULL,
            songs_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


init_db()


# 获取所有记录
@app.route('/api/records', methods=['GET'])
def get_records():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, record_date, songs_data FROM top10_records ORDER BY record_date DESC')
        rows = cursor.fetchall()
        conn.close()

        result = []
        for row in rows:
            try:
                songs = json.loads(row[2]) if row[2] else []
            except:
                songs = []

            # 确保有10首歌
            while len(songs) < 10:
                songs.append({"name": "", "artist": "", "album": "", "cover": ""})

            result.append({
                'id': row[0],
                'created_at': row[1],
                'songs': songs[:10]
            })

        return jsonify({'code': 200, 'data': result})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})


# 新增记录
@app.route('/api/record', methods=['POST'])
def add_record():
    try:
        data = request.json
        record_date = data.get('created_at')
        songs = data.get('songs', [])

        # 格式化日期
        if isinstance(record_date, str):
            record_date = record_date.split('T')[0]

        # 数据校验
        for i, song in enumerate(songs[:10]):
            if not song.get('name') or not song.get('artist'):
                return jsonify({'code': 400, 'msg': f'第{i + 1}首歌的曲名和歌手不能为空'})

        songs_json = json.dumps(songs[:10], ensure_ascii=False)

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO top10_records (record_date, songs_data) VALUES (?, ?)',
            (record_date, songs_json)
        )
        conn.commit()
        conn.close()

        return jsonify({'code': 200, 'msg': '保存成功'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})


# 更新记录
@app.route('/api/record/<int:record_id>', methods=['PUT'])
def update_record(record_id):
    try:
        data = request.json
        record_date = data.get('created_at')
        songs = data.get('songs', [])

        if isinstance(record_date, str):
            record_date = record_date.split('T')[0]

        songs_json = json.dumps(songs[:10], ensure_ascii=False)

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE top10_records SET record_date = ?, songs_data = ? WHERE id = ?',
            (record_date, songs_json, record_id)
        )
        conn.commit()
        conn.close()

        return jsonify({'code': 200, 'msg': '更新成功'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})


# 删除记录
@app.route('/api/record/<int:record_id>', methods=['DELETE'])
def delete_record(record_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM top10_records WHERE id = ?', (record_id,))
        conn.commit()
        conn.close()
        return jsonify({'code': 200, 'msg': '删除成功'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)})


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    path = 'static/' + path
    if os.path.exists(path):
        return send_file(path)
    else:
        return "File not found", 404


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8083, debug=True)


