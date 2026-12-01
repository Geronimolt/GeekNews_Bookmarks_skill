#!/usr/bin/env python3
"""Run the GeekNews feed monitor for the active Hermes profile."""
import importlib.util
import os
from pathlib import Path

home = Path(os.environ.get('HERMES_HOME', Path.home() / '.hermes')).expanduser()
helper = home / 'skills' / 'hada-bookmarks' / 'scripts' / 'hada_bookmark.py'
spec = importlib.util.spec_from_file_location('hada_bookmark', helper)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
raise SystemExit(module.monitor_feed())
