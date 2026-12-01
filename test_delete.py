import urllib.request, urllib.error


for task_id in (1, 999):
    req = urllib.request.Request(
        f"http://127.0.0.1:5000/tasks/{task_id}", method="DELETE"
    )
    try:
        resp = urllib.request.urlopen(req)
        print(task_id, "->", resp.status)
    except urllib.error.HTTPError as e:
        print(task_id, "->", e.code)