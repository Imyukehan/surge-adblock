"""Exercise the Surge JQ rule with representative Bilibili splash responses."""
from pathlib import Path
import json
import re
import shlex
import subprocess

module = (Path(__file__).resolve().parents[1] / "Domestic-Adblock.sgmodule").read_text()
line = next(line for line in module.splitlines() if line.startswith("http-response-jq ") and "index/splash" in line)
_, pattern, expression = line.split(maxsplit=2)
expression = shlex.split(expression)[0]
feed_script = next(line for line in module.splitlines() if line.startswith("Adblock.Bili.response.json"))
feed_pattern = re.search(r"pattern=([^,]+)", feed_script)[1]

for host in ("app.bilibili.com", "app.biliapi.net"):
    for path in ("splash/show", "splash/list", "splash/brand/list", "splash/event/list2", "index/splash"):
        for suffix in ("", "?build=999999"):
            url = f"https://{host}/x/v2/{path}{suffix}"
            assert re.search(pattern, url), url
            assert not re.search(feed_pattern, url), url

for path in ("feed/index", "feed/index/story", "feed/index/relate/story"):
    url = f"https://app.bilibili.com/x/v2/{path}?idx=0"
    assert re.search(feed_pattern, url), url
    assert not re.search(pattern, url), url

for url in (
    "https://app.bilibili.com/x/v2/splash/list_extra",
    "https://app.bilibili.com/x/v2/index/splash/other",
    "https://unrelated.example/x/v2/splash/list",
):
    assert not re.search(pattern, url), url


def rewrite(body):
    result = subprocess.run(
        ["jq", "-c", expression], input=json.dumps(body),
        text=True, capture_output=True, check=True,
    )
    return json.loads(result.stdout)


body = {
    "code": 0,
    "message": "OK",
    "ttl": 1,
    "data": {
        "list": [
            {
                "id": 123, "duration": 5, "begin_time": 1, "end_time": 9,
                "enable_pre_download": True, "name": "advertisement",
            },
            {"id": 456},
            None,
        ],
        "keep_ids": [123, 456],
        "show": [123],
        "preload": {"id": 123},
        "account": {},
        "event_list": [],
        "max_time": 30,
        "min_interval": 3600,
        "pull_interval": 900,
        "splash_request_id": "fixture",
        "other_config": {"enabled": True},
    },
}
expected = {
    "code": 0,
    "message": "OK",
    "ttl": 1,
    "data": {
        "list": [
            {
                "id": 123, "duration": 0, "begin_time": 2524579200, "end_time": 2524665599,
                "enable_pre_download": False, "name": "advertisement",
            },
            {"id": 456},
            None,
        ],
        "keep_ids": [123, 456],
        "max_time": 0,
        "min_interval": 31536000,
        "pull_interval": 31536000,
        "splash_request_id": "fixture",
        "other_config": {"enabled": True},
    },
}
assert rewrite(body) == expected
assert rewrite(expected) == expected
assert rewrite({**body, "code": "0"}) == {**expected, "code": "0"}

for payload in (
    [],
    None,
    {"code": 0, "data": {"list": []}},
    {"code": 0, "data": {"list": [{"id": 999}], "pull_interval": "unrecognized"}},
    {"code": -400, "data": {"list": [{"id": 999, "duration": 5}]}},
    {"code": -400, "message": "request error", "data": None},
    {"code": -400, "message": "request error"},
):
    assert rewrite(payload) == payload
print("OK: five splash endpoints disable presentation and prefetch, preserve IDs and leave feed filtering separate")
