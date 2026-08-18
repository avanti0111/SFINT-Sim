import requests, json, sys
url = 'http://127.0.0.1:8000/analytics/rejection_rates?group_by=route'
resp = requests.get(url)
print('Status:', resp.status_code)
if resp.status_code == 200:
    data = resp.json()
    print('First 5 groups:')
    for item in data[:5]:
        print(item)
else:
    print('Error:', resp.text)
