"""Architecture gates: package layout + adapter isolation (G-ARCH-AUTO)."""

from __future__ import annotations

import ast
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1] / "src" / "es_app"

REQUIRED_PACKAGES = (
    "plans",
    "lexicon",
    "ingest",
    "study",
    "exam",
    "progress",
    "speech",
    "adapters",
)

FORBIDDEN_OCR_IMPORT_PREFIXES = (
    "pytesseract",
    "es_app.adapters.tesseract_ocr",
    "es_app.adapters.fake_ocr",
)

DOMAIN_PACKAGES = ("plans", "study", "exam", "lexicon", "progress", "quiz")


def _iter_py_files(package: str):
    root = APP_ROOT / package
    if not root.is_dir():
        return
    yield from root.rglob("*.py")


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.add(node.module)
    return names


def test_package_layout_exists():
    missing = [name for name in REQUIRED_PACKAGES if not (APP_ROOT / name).is_dir()]
    assert not missing, f"missing packages under es_app: {missing}"
    for name in REQUIRED_PACKAGES:
        assert (APP_ROOT / name / "__init__.py").is_file()


def test_domain_modules_do_not_import_concrete_ocr():
    violations: list[str] = []
    for package in DOMAIN_PACKAGES:
        for path in _iter_py_files(package) or []:
            for mod in _imported_modules(path):
                if any(
                    mod == prefix or mod.startswith(prefix + ".")
                    for prefix in FORBIDDEN_OCR_IMPORT_PREFIXES
                ):
                    violations.append(f"{path.relative_to(APP_ROOT)} imports {mod}")
    assert not violations, "domain leaked concrete OCR:\n" + "\n".join(violations)
