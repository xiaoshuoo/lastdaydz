import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

@app.route('/notes')
def getNotes():
    if request.args.get('test_error') == '1':
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    idUser = request.args.get('id_user')
    if idUser and not idUser.isdigit():
        return jsonify({'error': "Некорректный параметр id_user"}), 400

    try:
        shinji = sqlite3.connect('notes.db')
        cur = shinji.cursor()
        # берем заметки вместе с логином автора
        q = 'SELECT notes.id, notes.title, users.login, notes.content, notes.created_at FROM notes JOIN users ON notes.id_user = users.id'
        if(idUser):
            cur.execute(q + ' WHERE notes.id_user = ?', (int(idUser),))
        else:
            cur.execute(q)
        rows = cur.fetchall()
        shinji.close()
    except sqlite3.Error as angel:
        # print(angel)
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    res = []
    for j in range(len(rows)):
        r = rows[j]
        parts = r[4].split('-')
        idStr = str(r[0])
        while len(idStr) < 5:
            idStr = '0' + idStr

        res.append({
            'id': idStr,
            'title_user': r[1] + ' - ' + r[2],
            'content': r[3],
            'formatted_date': parts[2] + '.' + parts[1] + '.' + parts[0]
        })

    return jsonify(res), 200

app.run(port=5000)
