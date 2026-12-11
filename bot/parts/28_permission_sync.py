# -*- coding: utf-8 -*-
"""Keep the source programmer's Telegram admin rights aligned with the bot's grantable rights."""

import asyncio as _ps_asyncio
import threading as _ps_threading

_PS_ORIGINAL_GROUP_ENSURE = globals().get("jk_prog_ensure")
_PS_ORIGINAL_CHANNEL_ENSURE = globals().get("jk_prog_channel_ensure")
_PS_LOCKS = {}
_PS_LOCKS_GUARD = _ps_threading.Lock()


def _ps_lock(chat_id):
    key = int(chat_id)
    with _PS_LOCKS_GUARD:
        return _PS_LOCKS.setdefault(key, _ps_threading.RLock())


def _ps_status(member, wanted):
    status = getattr(member, "status", None)
    enum = globals().get("ChatMemberStatus")
    try:
        if enum is not None and status == getattr(enum, wanted):
            return True
    except Exception:
        pass
    return str(status or "").lower().split(".")[-1] == wanted.lower()


def _ps_rights_match(member, fields, desired):
    privileges = getattr(member, "privileges", None)
    if privileges is None:
        return False
    return all(bool(getattr(privileges, field, False)) == bool(desired.get(field, False))
               for field in fields)


def _ps_set_title(client, chat_id):
    try:
        client.set_administrator_title(chat_id, int(JK_PROG_ID), "مبرمج السورس")
    except Exception:
        pass


def _ps_sync_group_rights(client, chat_id):
    try:
        member = client.get_chat_member(chat_id, int(JK_PROG_ID))
        if _ps_status(member, "OWNER"):
            return True
        if not _ps_status(member, "ADMINISTRATOR"):
            return False
        bot = jk_p_bot_privs(client, chat_id)
        if not bot or not bot.get("can_promote_members"):
            print(f"source permissions group {chat_id}: bot cannot promote admins", flush=True)
            return False
        fields = tuple(JK_P_ORDER)
        desired = {field: bool(bot.get(field)) for field in fields}
        if _ps_rights_match(member, fields, desired):
            jk_sync_admin(chat_id, int(JK_PROG_ID), ChatMemberStatus.ADMINISTRATOR)
            _ps_set_title(client, chat_id)
            return True
        if not getattr(member, "can_be_edited", True):
            print(f"source permissions group {chat_id}: source admin is not editable by this bot", flush=True)
            return False
        jk_p_apply(client, chat_id, int(JK_PROG_ID), desired, bot)
        _ps_set_title(client, chat_id)
        return True
    except Exception as exc:
        print(f"source permissions group {chat_id}: {type(exc).__name__}: {exc}", flush=True)
        return False


def _ps_sync_channel_rights(client, chat_id):
    try:
        member = client.get_chat_member(chat_id, int(JK_PROG_ID))
        if _ps_status(member, "OWNER"):
            return True
        if not _ps_status(member, "ADMINISTRATOR"):
            return False
        bot = jk_ch_bot_privs(client, chat_id)
        if not bot or not bot.get("can_promote_members"):
            print(f"source permissions channel {chat_id}: bot cannot promote admins", flush=True)
            return False
        fields = tuple(JK_CH_ORDER)
        desired = {field: bool(bot.get(field)) for field in fields}
        if _ps_rights_match(member, fields, desired):
            jk_sync_admin(chat_id, int(JK_PROG_ID), ChatMemberStatus.ADMINISTRATOR)
            _ps_set_title(client, chat_id)
            return True
        if not getattr(member, "can_be_edited", True):
            print(f"source permissions channel {chat_id}: source admin is not editable by this bot", flush=True)
            return False
        jk_ch_apply(client, chat_id, int(JK_PROG_ID), desired, bot, 0)
        _ps_set_title(client, chat_id)
        return True
    except Exception as exc:
        print(f"source permissions channel {chat_id}: {type(exc).__name__}: {exc}", flush=True)
        return False


def _ps_group_ensure(client, chat_id, tries=4):
    if not callable(_PS_ORIGINAL_GROUP_ENSURE):
        return False, "group permission handler unavailable"
    with _ps_lock(chat_id):
        result = _PS_ORIGINAL_GROUP_ENSURE(client, chat_id, tries)
        try:
            succeeded = bool(result[0])
        except Exception:
            succeeded = bool(result)
        if succeeded:
            _ps_sync_group_rights(client, chat_id)
        return result


def _ps_channel_ensure(client, chat_id):
    if not callable(_PS_ORIGINAL_CHANNEL_ENSURE):
        return False
    with _ps_lock(chat_id):
        _PS_ORIGINAL_CHANNEL_ENSURE(client, chat_id)
        return _ps_sync_channel_rights(client, chat_id)


# Existing event handlers and reconcilers resolve these globals when they execute.
if callable(_PS_ORIGINAL_GROUP_ENSURE):
    jk_prog_ensure = _ps_group_ensure
if callable(_PS_ORIGINAL_CHANNEL_ENSURE):
    jk_prog_channel_ensure = _ps_channel_ensure


# One assistant storage/developer group per bot.
# - Group reachable by the current assistant account  -> it is reused (never replaced).
# - Group gone / not reachable (deleted, or the assistant is a different account that is not in it)
#   -> the stale ids are dropped and a fresh group is created normally; the owner gets the join link.
# - Temporary Telegram trouble (flood wait, timeout, network) -> nothing is created and nothing is
#   shown; the next boot tries again, so a hiccup can never spawn a chain of groups.
_PS_ORIGINAL_ASSIST_GROUP_SETUP = globals().get("jk_ensure_assist_dev_group")
_PS_LOOKUP_DELAY = 2
_PS_TRANSIENT_NAMES = {"FloodWait", "SlowmodeWait", "TimeoutError", "Timeout", "ConnectionError",
                       "NetworkError", "InternalServerError", "ServiceUnavailable", "RPCTimeout",
                       "ConnectionResetError", "ServerError"}


def _ps_is_transient(exc):
    seen = 0
    while exc is not None and seen < 6:
        if type(exc).__name__ in _PS_TRANSIENT_NAMES or isinstance(exc, (_ps_asyncio.TimeoutError, ConnectionError, TimeoutError)):
            return True
        exc = exc.__cause__ or exc.__context__
        seen += 1
    return False


async def _ps_ensure_assist_dev_group(client, assistant_id):
    global JK_ASSIST_GROUP_NOTICE
    if not callable(_PS_ORIGINAL_ASSIST_GROUP_SETUP):
        raise RuntimeError("assistant group setup handler unavailable")

    group_key = f"{hmshelp}:AssistDevGroup"
    account_key = f"{hmshelp}:AssistDevGroupAccount"
    saved_group = r.get(group_key)

    # No saved group means first-time setup.
    if not saved_group:
        return await _PS_ORIGINAL_ASSIST_GROUP_SETUP(client, assistant_id)

    cached_group = None
    group_id = 0
    last_exc = None
    for attempt in range(3):
        try:
            group_id = int(saved_group)
            cached_group = await client.get_chat(group_id)
            last_exc = None
            break
        except Exception as exc:
            last_exc = exc
            if attempt < 2:
                await _ps_asyncio.sleep(_PS_LOOKUP_DELAY)

    if cached_group is None:
        if _ps_is_transient(last_exc):
            # Telegram hiccup: keep the saved group, stay silent, retry on the next boot.
            print(f"assistant storage group lookup deferred: {type(last_exc).__name__}: {last_exc}")
            JK_ASSIST_GROUP_NOTICE = ""
            return None
        # The old group is deleted or this assistant account cannot reach it: start a new one.
        print(f"assistant storage group {saved_group} unavailable ({type(last_exc).__name__}); creating a new one")
        r.delete(group_key)
        r.delete(account_key)
        try:
            JK_ASSIST_OWNER_INVITE.update(link="", group=0)
        except Exception:
            pass
        JK_ASSIST_GROUP_NOTICE = ""
        return await _PS_ORIGINAL_ASSIST_GROUP_SETUP(client, assistant_id)

    # Pin the successful lookup for this one setup call. The legacy setup function
    # looks up the group again and would otherwise create a replacement on a transient
    # lookup failure. This guarantees that a reachable saved group is never replaced.
    original_get_chat = client.get_chat

    async def _ps_sticky_get_chat(chat_id, *args, **kwargs):
        try:
            if int(chat_id) == group_id:
                return cached_group
        except Exception:
            pass
        return await original_get_chat(chat_id, *args, **kwargs)

    try:
        client.get_chat = _ps_sticky_get_chat
    except Exception as exc:
        # Cannot pin safely: skip this boot quietly instead of risking a duplicate group.
        print(f"assistant storage group pin failed: {type(exc).__name__}: {exc}")
        JK_ASSIST_GROUP_NOTICE = ""
        return None

    JK_ASSIST_GROUP_NOTICE = ""
    try:
        # The helper account may have changed; mark it only after the old group is
        # confirmed accessible so the setup function reuses that exact group.
        r.set(account_key, int(assistant_id))
        return await _PS_ORIGINAL_ASSIST_GROUP_SETUP(client, assistant_id)
    finally:
        try:
            client.get_chat = original_get_chat
        except Exception:
            pass


if callable(_PS_ORIGINAL_ASSIST_GROUP_SETUP):
    jk_ensure_assist_dev_group = _ps_ensure_assist_dev_group
