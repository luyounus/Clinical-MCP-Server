"""Shared pytest fixtures."""

import pytest


@pytest.fixture
def actor() -> str:
    return "test-actor"
