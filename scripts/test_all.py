import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:5000"


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req)
        text = resp.read().decode()
        return resp.status, (json.loads(text) if text else None)
    except urllib.error.HTTPError as e:
        text = e.read().decode()
        return e.code, (json.loads(text) if text else None)


def login(email, password):
    status, body = call("POST", "/login", {"email": email, "password": password})
    return body["token"] if status == 200 else None


# 1. register two users (409 just means they already exist)
for email in ("ada@gmail.com", "ben@gmail.com"):
    print("register", email, call("POST", "/register", {"email": email, "password": "password123"})[0])

# 2. log both in
token_a = login("ada@gmail.com", "password123")
token_b = login("ben@gmail.com", "password123")
print("login Ada:", bool(token_a), "| login Ben:", bool(token_b))

# 3. Ada creates a task
status, task = call("POST", "/tasks", {"title": "Buy car"}, token_a)
print("Ada creates task:", status, task)
task_id = task["id"]

# 4. each user lists tasks
print("Ada list:", call("GET", "/tasks", token=token_a))
print("Ben list:", call("GET", "/tasks", token=token_b))

# 5. cross-user checks (expect 403)
print("Ben GET Ada's task:", call("GET", f"/tasks/{task_id}", token=token_b)[0])
print("Ben DELETE Ada's task:", call("DELETE", f"/tasks/{task_id}", token=token_b)[0])

# 6. Ada updates and deletes her own task
print("Ada marks done:", call("PUT", f"/tasks/{task_id}", {"done": 1}, token_a)[0])
print("Ada deletes:", call("DELETE", f"/tasks/{task_id}", token=token_a)[0])

# 7. missing task and no token
print("Missing task:", call("GET", "/tasks/999", token=token_a)[0])
print("No token:", call("GET", "/tasks")[0])