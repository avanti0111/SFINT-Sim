import sqlite3, requests, json, sys

def get_one_specimen_id(db_path='sfint.db'):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT specimen_id FROM specimens LIMIT 1')
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

specimen_id = get_one_specimen_id()
if not specimen_id:
    print('No specimen found')
    sys.exit(1)

url = f'http://127.0.0.1:8000/specimens/{specimen_id}'
resp = requests.get(url)
print('Status:', resp.status_code)
print('Response:', resp.json())

risk_url = f'http://127.0.0.1:8000/specimens/{specimen_id}/risk'
risk_resp = requests.get(risk_url)
print('Risk status:', risk_resp.status_code)
print('Risk response:', risk_resp.json())
