"""Check that the Goofish additions target only the intended endpoints and ad cards."""
import json
from pathlib import Path
import re
import shlex
import subprocess

module = Path(__file__).resolve().parents[1] / "Domestic-Adblock.sgmodule"
lines = module.read_text().splitlines()
mocks = [re.compile(line.split()[0]) for line in lines if "data-type=text" in line and "goofish" in line]
_, pattern, expression = next(line for line in lines if line.startswith("http-response-jq ") and "goofish" in line).split(maxsplit=2)
expression = shlex.split(expression)[0]

for host in ("acs.m.goofish.com", "g-acs.m.goofish.com"):
    base = f"https://{host}/gw/"
    for endpoint in ("mtop.idle.splash.ads", "mtop.idle.ad.expose"):
        assert any(mock.search(base + endpoint + "/1.0/") for mock in mocks), (host, endpoint)
    assert not any(mock.search(base + "mtop.idle.ad.expose_other") for mock in mocks)
    assert re.search(pattern, base + "mtop.taobao.idle.item.recommend/1.0/")
    for endpoint in ("mtop.taobao.idle.item.recommendextra", "mtop.taobao.idle.item.detail"):
        assert not re.search(pattern, base + endpoint)
        assert not any(mock.search(base + endpoint) for mock in mocks)

normal = [{"cardData": {"bizType": "product"}}, {"unknown": True}, {"cardData": []}, None, "future"]
response = {"data": {"cardList": [normal[0], {"cardData": {"bizType": "mamaAD"}}, *normal[1:]], "keep": True}}
expected = {"data": {"cardList": normal, "keep": True}}
for body, output in ((response, expected), ({"data": {"cardList": {}}}, {"data": {"cardList": {}}}), ([], [])):
    result = subprocess.run(
        ["jq", "-c", expression], input=json.dumps(body),
        text=True, capture_output=True, check=True,
    )
    assert json.loads(result.stdout) == output, body
print("OK: both Goofish hosts cover splash endpoints; only mamaAD recommendation cards are removed")
