"""Runtime dependency smoke test for django-slugify-processor.

Import every module in the package, then slugify through both public entry
points. Run it where only ``[project].dependencies`` are installed, so an
import that needs a dependency group fails here rather than on PyPI::

    uvx --isolated --no-cache --from . python scripts/runtime_dep_smoketest.py
"""

from __future__ import annotations

import importlib
import pkgutil
import sys

import django
from django.conf import settings
from django.template import engines

PACKAGE = "django_slugify_processor"


def replace_cpp(value: str) -> str:
    """Replace ``C++`` so the result proves a processor ran."""
    return value.replace("C++", "cpp")


def main() -> int:
    """Return 0 when both entry points apply the configured processor."""
    settings.configure(
        INSTALLED_APPS=[PACKAGE],
        SLUGIFY_PROCESSORS=[f"{__name__}.{replace_cpp.__name__}"],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
            },
        ],
    )
    django.setup()

    package = importlib.import_module(PACKAGE)
    for module in pkgutil.walk_packages(package.__path__, f"{PACKAGE}."):
        importlib.import_module(module.name)

    text = importlib.import_module(f"{PACKAGE}.text")
    template = engines["django"].from_string(
        "{% load slugify_processor %}{{ value|slugify }}",
    )
    results = {
        "text.slugify": text.slugify("C++ Guide"),
        "slugify filter": template.render({"value": "C++ Guide"}),
    }
    failures = {name: slug for name, slug in results.items() if slug != "cpp-guide"}
    for name, slug in failures.items():
        sys.stderr.write(f"{name}: expected 'cpp-guide', got {slug!r}\n")
    if not failures:
        sys.stdout.write(f"{PACKAGE} {package.__version__} from {package.__file__}\n")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
