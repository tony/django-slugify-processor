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
import typing as t

import django
from django.conf import settings
from django.template import engines

if t.TYPE_CHECKING:
    from collections.abc import Callable

PACKAGE = "django_slugify_processor"


def replace_cpp(value: str) -> str:
    """Replace ``C++`` so the result proves a processor ran."""
    return value.replace("C++", "cpp")


def check_entry_points() -> list[str]:
    """Return one labelled failure per entry point that misses the processor.

    Importing a module does not run its functions, so a dependency imported
    inside one only fails here.
    """
    text = importlib.import_module(f"{PACKAGE}.text")
    template = engines["django"].from_string(
        "{% load slugify_processor %}{{ value|slugify }}",
    )
    entry_points: dict[str, Callable[[], str]] = {
        "text.slugify": lambda: text.slugify("C++ Guide"),
        "slugify filter": lambda: template.render({"value": "C++ Guide"}),
    }
    failures: list[str] = []
    for name, slugify in entry_points.items():
        try:
            slug = slugify()
        except ImportError as exc:
            failures.append(f"{name}: {exc!r}")
        else:
            if slug != "cpp-guide":
                failures.append(f"{name}: expected 'cpp-guide', got {slug!r}")
    return failures


def main() -> int:
    """Return 0 when every module imports and both entry points pass."""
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

    failures = check_entry_points()
    if failures:
        sys.stderr.write("\n".join(failures) + "\n")
        return 1
    sys.stdout.write(f"{PACKAGE} {package.__version__} from {package.__file__}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
