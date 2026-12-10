"""Run against the actual Docker service, not a mock model."""
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree
import json
import os

base = os.environ.get("HANDWRITING_URL", "http://127.0.0.1:8098").rstrip("/")
def get(path, data=None, headers=None):
    with urlopen(Request(base + path, data=data, headers=headers or {}), timeout=60) as response:
        return response.read(), response

assert json.loads(get('/healthz')[0]) == {'status':'ready'}
page = get('/')[0]
assert b'generate-svg' in page and b'sparkle-container' in page
assert get('/static/pop.png')[0].startswith(b'\x89PNG')
assert json.loads(get('/auth-status')[0])['spotify_enabled'] is False
for text in ("Hello from Wilmington", "XYZ work too", "It's 5:10 PM in Wilmington, NC"):
    xml, response = get('/generate-svg', urlencode({'text':text}).encode())
    assert response.headers.get_content_type() == 'image/svg+xml'
    assert response.headers['Cache-Control'] == 'no-store'
    root = ElementTree.fromstring(xml)
    assert root.tag.endswith('}svg')
    assert root.findall('.//{http://www.w3.org/2000/svg}path')
for size, expected in [(2050, 413)]:
    try:
        get('/generate-svg', b'text=' + b'a' * size)
        raise AssertionError('Expected rejection of oversized input')
    except HTTPError as error:
        assert error.code == expected
print('Verified the UI, bundled assets, and real SVG output from the recovered checkpoint.')
