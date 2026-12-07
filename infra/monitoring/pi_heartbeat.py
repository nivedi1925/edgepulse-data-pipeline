import requests

URL = "https://httpbin.org"

res = requests.get(URL)

print(res.status_code)