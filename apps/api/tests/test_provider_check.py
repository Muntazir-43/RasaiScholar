import pytest

from rasaischolar.provider_check import check

CONFIG = """RASAISCHOLAR_GOOGLE_CLIENT_ID=123-offlinecanary.apps.googleusercontent.com
RASAISCHOLAR_GOOGLE_CLIENT_SECRET=private-canary
RASAISCHOLAR_GOOGLE_REDIRECT_URI=http://127.0.0.1:3000/api/oauth/gmail/callback
RASAISCHOLAR_GEMINI_API_KEY=key-canary
RASAISCHOLAR_GEMINI_MODEL=gemini-3.5-flash-lite
"""


@pytest.mark.parametrize(("content", "expected"), [
    (CONFIG, 0),
    ("", 1),
    (CONFIG.replace("callback", "callback/"), 1),
    (CONFIG.replace("private-canary", "<placeholder>"), 1),
    (CONFIG.replace("key-canary", "${SECRET}"), 1),
    (CONFIG.replace("flash-lite", "other"), 1),
    (CONFIG + "NEXT_PUBLIC_EXAMPLE=private-canary", 1),
])
def test_file_only_check_never_echoes_values(tmp_path, capsys, monkeypatch, content, expected):
    path = tmp_path / ".env"
    path.write_text(content, encoding="utf8")
    monkeypatch.setenv("SECRET", "hidden-canary")
    assert check(path) == expected
    output = capsys.readouterr()
    assert "canary" not in output.out + output.err
    assert "No provider access tested" in output.out
