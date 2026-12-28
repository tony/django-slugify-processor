"""Tests for the runtime dependency smoke test script."""

from __future__ import annotations

import typing as t

import pytest

from scripts import runtime_dep_smoketest


@pytest.fixture(autouse=True)
def smoke_settings(settings: t.Any) -> None:
    """Configure Django the way the script does."""
    settings.INSTALLED_APPS = ["django_slugify_processor"]
    settings.SLUGIFY_PROCESSORS = ["scripts.runtime_dep_smoketest.replace_cpp"]
    settings.TEMPLATES = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
        },
    ]


def test_check_entry_points_passes() -> None:
    """Both entry points apply the configured processor."""
    assert runtime_dep_smoketest.check_entry_points() == []


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("django_slugify_processor.text.slugify", "text.slugify"),
        (
            "django_slugify_processor.templatetags.slugify_processor._slugify",
            "slugify filter",
        ),
    ],
    ids=["text", "filter"],
)
def test_check_entry_points_reports_missing_dependency(
    monkeypatch: pytest.MonkeyPatch,
    target: str,
    expected: str,
) -> None:
    """A dependency missing inside one entry point fails that check alone."""

    def missing_dependency(*args: object, **kwargs: object) -> t.NoReturn:
        msg = "No module named 'undeclared'"
        raise ModuleNotFoundError(msg, name="undeclared")

    monkeypatch.setattr(target, missing_dependency)

    failures = runtime_dep_smoketest.check_entry_points()

    assert [failure.partition(":")[0] for failure in failures] == [expected]
    assert "undeclared" in failures[0]


def test_check_entry_points_reports_wrong_slug(settings: t.Any) -> None:
    """A processor that never runs fails both checks."""
    settings.SLUGIFY_PROCESSORS = []

    assert runtime_dep_smoketest.check_entry_points() == [
        "text.slugify: expected 'cpp-guide', got 'c-guide'",
        "slugify filter: expected 'cpp-guide', got 'c-guide'",
    ]
