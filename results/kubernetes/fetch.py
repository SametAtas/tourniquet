"""Download the failed Kubernetes builds in builds.txt, each with the three good runs of the same job before it.

    python3 fetch.py            # about 2 GB into runs/

The logs come from the public bucket kubernetes-ci-logs. Old runs are deleted there after some time, so some may be missing.
"""
import concurrent.futures
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

LIST = "https://storage.googleapis.com/storage/v1/b/kubernetes-ci-logs/o"
FILE = "https://storage.googleapis.com/kubernetes-ci-logs/"


def get(url):
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=40) as answer:
                return answer.read()
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
        except OSError:
            pass
    return None


def listing(prefix, folders):
    found, token = [], None
    while True:
        query = {"prefix": prefix, "maxResults": 1000}
        if folders:
            query["delimiter"] = "/"
        if token:
            query["pageToken"] = token
        page = json.loads(get(LIST + "?" + urllib.parse.urlencode(query)) or b"{}")
        found += page.get("prefixes", []) if folders else [item["name"] for item in page.get("items", [])]
        token = page.get("nextPageToken")
        if not token:
            return found


def result(job, run):
    data = get(f"{FILE}logs/{job}/{run}/finished.json")
    return json.loads(data).get("result") if data else None


def fetch(job, run):
    runs = sorted((int(p.split("/")[2]) for p in listing(f"logs/{job}/", True) if p.split("/")[2].isdigit()))
    good = []
    for earlier in reversed([r for r in runs if r < int(run)][-40:]):
        if result(job, earlier) == "SUCCESS":
            good.append(earlier)
        if len(good) == 3:
            break
    if len(good) < 3:
        return f"{job} {run}: its good runs are gone"
    folder = f"runs/{job}/{run}"
    os.makedirs(folder, exist_ok=True)
    wanted = {"bad.log": f"logs/{job}/{run}/build-log.txt"}
    wanted |= {f"good{n}.log": f"logs/{job}/{g}/build-log.txt" for n, g in enumerate(good)}
    reports = [name for name in listing(f"logs/{job}/{run}/", False) if re.search(r"junit.*\.xml$", name)]
    wanted |= {f"junit{n}.xml": name for n, name in enumerate(reports[:40])}
    for name, source in wanted.items():
        with open(f"{folder}/{name}", "wb") as out:
            out.write(get(FILE + urllib.parse.quote(source)) or b"")
    return f"{job} {run}: ok"


if __name__ == "__main__":
    with open("builds.txt") as builds, concurrent.futures.ThreadPoolExecutor(12) as pool:
        for line in pool.map(lambda b: fetch(*b.split()[1:3]), builds.read().splitlines()):
            print(line, flush=True)
