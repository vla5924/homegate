from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def test_docker_build_pins_base_images_and_python_dependencies():
    dockerfile = (REPOSITORY_ROOT / "Dockerfile").read_text(encoding="utf-8")
    lockfile = REPOSITORY_ROOT / "backend" / "requirements.lock"

    assert "node:24-alpine@sha256:" in dockerfile
    assert "python:3.12-slim@sha256:" in dockerfile
    assert "--require-hashes" in dockerfile
    assert lockfile.exists()
    locked = lockfile.read_text(encoding="utf-8")
    assert "--hash=sha256:" in locked
