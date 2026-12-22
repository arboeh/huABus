# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2025-2026 arboeh

"""Package entry point for `python -m bridge`."""

import asyncio

from .main import _run

asyncio.run(_run())
