"""Service images build and start, migrations parse, health checks can query."""

import configparser
import re
from pathlib import Path

import pytest

SERVICES = Path(__file__).resolve().parents[2] / "services"


ROOT = SERVICES.parent
ALL_DOCKERFILES = sorted(
    path
    for pattern in ("services/**/Dockerfile*", "templates/*/skeleton/Dockerfile", "extensions/**/Dockerfile")
    for path in ROOT.glob(pattern)
)


@pytest.mark.parametrize("dockerfile", ALL_DOCKERFILES, ids=lambda p: str(p.relative_to(ROOT).parent))
def test_no_dockerfile_recreates_the_existing_nogroup(dockerfile: Path) -> None:
    # Base images already have uid/gid 65534, so creating it fails and the image does not build.
    # Comments may quote the command to explain why it is absent; only instructions count.
    instructions = "\n".join(ln for ln in dockerfile.read_text().splitlines() if not ln.lstrip().startswith("#"))
    assert not re.search(r"(addgroup|groupadd)[^&\n]*(-g|--gid)[ =]+65534", instructions)


@pytest.mark.parametrize("ini", sorted(SERVICES.glob("*/alembic.ini")), ids=lambda p: p.parent.name)
def test_alembic_config_is_valid_and_shipped(ini: Path) -> None:
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(ini)
    assert parser["alembic"].get("version_path_separator", "os") in ("space", "os", ":", ";")
    assert re.search(r"^COPY .*alembic\.ini", (ini.parent / "Dockerfile").read_text(), re.MULTILINE)


def test_no_health_check_runs_untyped_sql() -> None:
    # SQLAlchemy 2 refuses a plain string, so such a check always reports the database down.
    offenders = [
        str(path.relative_to(SERVICES))
        for path in SERVICES.glob("*/app/database.py")
        if re.search(r"execute\(\s*[\"']", path.read_text())
    ]
    assert not offenders


def test_numpy_pins_have_wheels_for_the_images_python() -> None:
    # numpy below 2.1 has no Python 3.13 wheel, so the image build compiles it for an hour.
    old = [
        f"{path.relative_to(SERVICES)}: {pin}"
        for path in SERVICES.glob("*/requirements*.txt")
        for pin in re.findall(r"^numpy==(\d+\.\d+)", path.read_text(), re.MULTILINE)
        if tuple(map(int, pin.split("."))) < (2, 1)
    ]
    assert not old


@pytest.mark.parametrize("dockerfile", sorted(SERVICES.glob("*/Dockerfile")), ids=lambda p: p.parent.name)
def test_healthcheck_imports_only_what_the_image_installs(dockerfile: Path) -> None:
    modules = re.findall(r'CMD python -c "import (requests|httpx)', dockerfile.read_text())
    requirements = dockerfile.parent / "requirements.txt"
    for module in modules:
        assert re.search(rf"^{module}\b", requirements.read_text(), re.MULTILINE), module
