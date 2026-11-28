"""cip scripts print emoji; they must not crash when stdout is a cp1252 pipe or file."""

import base64
import os
import subprocess
import sys
from pathlib import Path

CIP = Path(__file__).resolve().parent.parent / "cip"

# 1x1 transparent PNG
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def _run(args, tmp_path):
    env = dict(os.environ)
    # Point the home directory at tmp_path so no local config can be picked up.
    env.update({"HOME": str(tmp_path), "USERPROFILE": str(tmp_path)})
    # PYTHONIOENCODING=cp1252 reproduces a Windows console/pipe on any platform.
    env.update({"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"})
    return subprocess.run(
        [sys.executable, *map(str, args)],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        env=env,
        cwd=tmp_path,
        encoding="utf-8",
        errors="replace",
    )


def test_render_html_survives_non_utf8_stdout(tmp_path):
    images = tmp_path / "cip"
    images.mkdir()
    (images / "a.png").write_bytes(PNG)
    out = tmp_path / "out.html"

    result = _run(
        [CIP / "render-html.py", "--brand", "Cafe", "--images", images, "--output", out],
        tmp_path,
    )

    assert result.returncode == 0, result.stderr
    assert "HTML presentation generated" in result.stdout
    assert "Cafe" in out.read_text(encoding="utf-8")



def test_search_brief_survives_non_utf8_stdout(tmp_path):
    # search.py --cip-brief prints emoji section headers; it only reads the bundled CSVs.
    result = _run([CIP / "search.py", "tech startup", "--cip-brief", "--brand", "Cafe"], tmp_path)

    assert "UnicodeEncodeError" not in result.stderr, result.stderr
    assert result.returncode == 0, result.stderr
    assert "INDUSTRY" in result.stdout
