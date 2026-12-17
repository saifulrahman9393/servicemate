from datetime import date, datetime, timedelta
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__, static_folder='static', static_url_path='/static')
DB_FILE = 'servicemate.db'


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def init_db():
    # Creates the table the first time the app runs
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            category      TEXT NOT NULL,
            warranty_end  TEXT,
            last_service  TEXT NOT NULL,
            interval_days INTEGER NOT NULL,
            notes         TEXT
        )
    ''')
    conn.commit()
    conn.close()


def to_date(text):
    # Turns '2026-12-31' into a date object (raises ValueError if invalid)
    return datetime.strptime(text, '%Y-%m-%d').date()


def add_status(row):
    # Turns a database row into a dictionary and adds the calculated status
    item = dict(row)
    today = date.today()

    # Service status
    next_service = to_date(item['last_service']) + timedelta(days=item['interval_days'])
    days_left = (next_service - today).days
    item['next_service'] = next_service.isoformat()
    item['service_days_left'] = days_left
    if days_left < 0:
        item['service_status'] = 'overdue'
    elif days_left <= 7:
        item['service_status'] = 'soon'
    else:
        item['service_status'] = 'ok'

    # Warranty status
    if item['warranty_end']:
        warranty_left = (to_date(item['warranty_end']) - today).days
        if warranty_left < 0:
            item['warranty_status'] = 'expired'
        elif warranty_left <= 30:
            item['warranty_status'] = 'expiring'
        else:
            item['warranty_status'] = 'active'
    else:
        item['warranty_status'] = 'none'

    return item


def load_items():
    conn = get_db()
    rows = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    items = [add_status(row) for row in rows]
    items.sort(key=lambda i: i['service_days_left'])  # most urgent first
    return items


@app.route('/')
def home():
    return app.send_static_file('index.html')


@app.route('/api/items', methods=['GET'])
def list_items():
    return jsonify(load_items())


@app.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    category = (data.get('category') or '').strip()
    last_service = data.get('last_service') or ''
    warranty_end = data.get('warranty_end') or None
    notes = (data.get('notes') or '').strip()

    try:
        interval_days = int(data.get('interval_days'))
        to_date(last_service)
        if warranty_end:
            to_date(warranty_end)
    except (TypeError, ValueError):
        return jsonify({'error': 'Please enter valid dates and a number of days.'}), 400

    if not name or not category or interval_days < 1:
        return jsonify({'error': 'Name, category and a positive interval are required.'}), 400

    conn = get_db()
    conn.execute(
        'INSERT INTO items (name, category, warranty_end, last_service, interval_days, notes) '
        'VALUES (?, ?, ?, ?, ?, ?)',
        (name, category, warranty_end, last_service, interval_days, notes),
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Item added'}), 201


@app.route('/api/items/<int:item_id>/serviced', methods=['POST'])
def mark_serviced(item_id):
    conn = get_db()
    conn.execute('UPDATE items SET last_service = ? WHERE id = ?',
                 (date.today().isoformat(), item_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Marked as serviced today'})


@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    conn = get_db()
    conn.execute('DELETE FROM items WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Item deleted'})


@app.route('/api/summary')
def summary():
    items = load_items()
    return jsonify({
        'total': len(items),
        'overdue': len([i for i in items if i['service_status'] == 'overdue']),
        'soon': len([i for i in items if i['service_status'] == 'soon']),
        'warranty': len([i for i in items if i['warranty_status'] == 'expiring']),
    })


if __name__ == '__main__':
    init_db()
    app.run(debug=True)