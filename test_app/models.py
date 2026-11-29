"""Django models for django-slugify-processor test app."""

from __future__ import annotations

import django_extensions.db.fields
from django.db import models
from django.db.models.expressions import Combinable

from django_slugify_processor.text import slugify


class MyModel(models.Model):
    """Test model for django-slugify-processor."""

    title: models.CharField[str | int | Combinable, str] = models.CharField(
        max_length=255
    )
    django_extensions_slug = django_extensions.db.fields.AutoSlugField(
        populate_from="title",
        slugify_function=slugify,
    )
