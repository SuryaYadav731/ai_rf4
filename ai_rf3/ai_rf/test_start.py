import requests
requests.post("http://127.0.0.1:8000/api/pipeline/stop")
requests.post("http://127.0.0.1:8000/api/pipeline/reset")
r = requests.post("http://127.0.0.1:8000/api/pipeline/start")
print(r.text)
