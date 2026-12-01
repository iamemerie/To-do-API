import json
import urllib.request

req = urllib.request.Request(
    "http://127.0.0.1:5000/tasks",
    data=json.dumps({"title": "My First Python Code"}).encode(),
    headers={"Content-Type": "application/json"},
    method="POST", 
) 
print(urllib.request.urlopen(req).read().decode())