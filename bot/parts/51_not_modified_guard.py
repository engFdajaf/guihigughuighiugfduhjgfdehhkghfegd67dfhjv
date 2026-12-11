# -*- coding: utf-8 -*-
"""Editing a message with the same content (MESSAGE_NOT_MODIFIED) is treated as done instead of a traceback; see bot/msg_guard.py."""
try:
    from bot import msg_guard as _jk51_guard
    _jk51_guard.install()
except Exception as _jk51_exc:
    print(f"not-modified guard: {type(_jk51_exc).__name__}: {_jk51_exc}", flush=True)
