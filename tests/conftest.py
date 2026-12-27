"""Shared pytest configuration and custom marker registration."""


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "slow: long-running live-replay or large-prime tests (deselect with -m 'not slow')",
    )
