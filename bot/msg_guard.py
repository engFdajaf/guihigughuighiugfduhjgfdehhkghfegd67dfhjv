# -*- coding: utf-8 -*-
"""MESSAGE_NOT_MODIFIED is harmless: Telegram only says the edit changed nothing (a button pressed twice, same text again).

Without a guard every such edit raises inside a handler and prints a long traceback in the server console, and the rest of
that handler never runs. install() wraps pyrogram's edit methods once, for both the sync (thread) and async (coroutine)
way of calling them, so the edit is simply treated as done. Every other error still propagates unchanged.
Used by the factory (factory/handlers/__init__.py) and by every child bot (bot/parts/51_not_modified_guard.py).
"""
import functools
import inspect

EDIT_METHODS = ("edit_message_text", "edit_message_caption", "edit_message_reply_markup", "edit_message_media",
                "edit_inline_text", "edit_inline_caption", "edit_inline_reply_markup", "edit_inline_media")
_MARK = "_jk_not_modified_guard"


def _wrap(orig, exc_type):
    @functools.wraps(orig)
    def wrapper(self, *args, **kwargs):
        try:
            result = orig(self, *args, **kwargs)
        except exc_type:
            return None
        if inspect.isawaitable(result):
            async def guarded():
                try:
                    return await result
                except exc_type:
                    return None
            return guarded()
        return result
    setattr(wrapper, _MARK, True)
    return wrapper


def install(client_cls=None, exc_type=None):
    """Idempotent. Returns how many methods were wrapped."""
    if client_cls is None or exc_type is None:
        from pyrogram import Client as client_cls
        from pyrogram.errors import MessageNotModified as exc_type
    done = 0
    for name in EDIT_METHODS:
        orig = getattr(client_cls, name, None)
        if orig is None or getattr(orig, _MARK, False):
            continue
        setattr(client_cls, name, _wrap(orig, exc_type))
        done += 1
    return done
