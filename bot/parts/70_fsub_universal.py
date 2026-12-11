# -*- coding: utf-8 -*-
"""الاشتراك الاجباري على *كل* استخدام للبوت (مش الاوامر الاساسية بس).

قبل كده بوابة الجروبات كانت بتطلب الاشتراك بس لو الرسالة شبه "امر اساسي" من قايمة ثابتة (كتم، رفع، شغل ...).
فاوامر زي «كت» و«كت تويت» و«اعلام» و«ديمون» و«عواصم» وباقي الالعاب والتسلية، وكمان الاوامر المضافة والردود،
واجابات اللعبة الشغالة، وازرار القوائم (inline) واستعلامات inline كانت بتعدي من غير ما البوت يطلب الاشتراك.

الملف ده بيقفل الثغرات دي من غير ما يلمس الملفات المختومة:

  1. fs_is_group_command بتتوسع: اي كلمة/جملة امر البوت بيفهمها فعلا (JK_ENT + الاختصارات + كلمات الالعاب
     + الاوامر المضافة + الردود + اجابة لعبة شغالة) بتاخد رسالة الاشتراك لو العضو مش مشترك.
  2. كل ضغطة زرار (callback) من عضو مش مشترك بتتمنع بتنبيه منبثق (النافذة) بس، من غير رسالة جديدة، في الخاص والجروبات.
  3. كل استعلام inline من عضو مش مشترك بيتحول لزرار "اشترك" بدل النتايج.

الدردشة العادية بين الاعضاء (من غير اي امر للبوت) لسه مش بتتلمس، زي ما كانت.
"""
import re as _fs70_re

# كلمات موجودة في قايمة الالعاب لكنها كلام عادي لو اتكتبت لوحدها
FS70_AMBIGUOUS = {"انا", "تم"}

_FS70_PUNCT = _fs70_re.compile(r"[؟?!.,،؛:]+$")
FS70_MAX_WORDS = 4
FS70_ALERT = "⌁: عذࢪاً عمࢪي انت غيࢪ مشتࢪك بقناه البوت"

_fs70_orig_is_group_command = fs_is_group_command
_FS70_CACHE = {"sig": None, "words": frozenset()}


def _fs70_n(text):
    t = fs_norm_cmd(text).lstrip("!.#")
    return _FS70_PUNCT.sub("", t).strip()


def _fs70_variants(word):
    n = _fs70_n(word)
    if not n:
        return set()
    out = {n}
    if n.startswith("ال") and len(n) > 4:
        out.add(n[2:])
    elif not n.startswith("ال"):
        out.add("ال" + n)
    return out


def fs70_command_words():
    """كل الكلمات/العبارات (متطبعة) اللي البوت بيرد عليها كامر. بتتحدث لو JK_ENT اتغير."""
    ent = globals().get("JK_ENT") or {}
    extra = globals().get("JK_ALIAS_EXTRA") or {}
    games = globals().get("JK_GAME_CMD_WORDS") or ()
    sig = (len(ent), len(extra), len(games))
    if _FS70_CACHE["sig"] == sig:
        return _FS70_CACHE["words"]
    words = set()
    sources = [ent, extra, games,
               globals().get("JK_GROUP_GAMES") or (), globals().get("JK_GROUP_FUN") or ()]
    for src in sources:
        for key in src:
            words |= _fs70_variants(key)
    words -= {_fs70_n(x) for x in FS70_AMBIGUOUS}
    words.discard("")
    _FS70_CACHE["sig"] = sig
    _FS70_CACHE["words"] = frozenset(words)
    return _FS70_CACHE["words"]


def _fs70_strip_bot_prefix(text):
    t = (text or "").strip()
    mine = str(globals().get("botUsername") or "").strip().lstrip("@")
    if mine and t.lower().startswith("@" + mine.lower()):
        t = t[len(mine) + 1:].strip()
    try:
        name = (get_bot_name() or "").strip()
        if name and (t == name or t.startswith(name + " ")):
            t = t[len(name):].strip()
    except Exception:
        pass
    return t


def _fs70_stored(chat_id, text):
    """هل النص ده امر مضاف او رد (خاص بالجروب او عام) او رد عشوائي مسجل في البوت؟"""
    if not text or len(text) > 200:
        return False
    try:
        keys = (
            f"{chat_id}:Custom:{chat_id}{hmshelp}&text={text}",
            f"Custom:{hmshelp}&text={text}",
            f"{text}:filter:{hmshelp}{chat_id}",
            f"{text}:filter:{hmshelp}",
            f"{text}:randomFilter:{chat_id}{hmshelp}",
        )
        for key in keys:
            if r.get(key):
                return True
    except Exception as e:
        print(f"fsub70 stored lookup: {type(e).__name__}", flush=True)
    return False


def _fs70_game_running(chat_id):
    try:
        return bool(r.get(f"{chat_id}:jkgame:{hmshelp}") or r.get(f"{chat_id}:game:{hmshelp}")
                    or r.get(f"{chat_id}:gameEmoji:{hmshelp}"))
    except Exception:
        return False


def fs70_extra_usage(text, message=None):
    """True لو الرسالة استخدام للبوت مش مغطى بقايمة fs_is_group_command الاصلية."""
    raw = _fs70_strip_bot_prefix(text)
    if not raw:
        return False
    kind = fs_reply_kind(message) if message is not None else "none"
    if kind == "human":
        return False                      # كلام بين الاعضاء، مش امر للبوت
    chat = getattr(message, "chat", None)
    chat_id = getattr(chat, "id", None)
    n = _fs70_n(raw)
    words = n.split()
    if not words or len(words) > FS70_MAX_WORDS:
        # الجمل الطويلة كلام عادي، الا لو هي امر مضاف / رد مسجل بالنص كامل
        return bool(chat_id is not None and _fs70_stored(chat_id, raw))
    known = fs70_command_words()
    if n in known:
        return True
    try:
        if jk_ent_resolve(raw):
            return True
    except Exception:
        pass
    # "كت تويت 5" / "اعلام @user": كلمة/كلمتين امر + باقي الكلام ارقام او منشن
    for size in (2, 1):
        head = " ".join(words[:size])
        rest = words[size:]
        if (len(words) > size and head in known
                and all(w.startswith("@") or w.isdigit() for w in rest)):
            return True
    if chat_id is not None:
        if _fs70_stored(chat_id, raw):
            return True
        if kind == "bot" or _fs70_game_running(chat_id):
            return True                    # اجابة على لعبة / رد على رسالة البوت
    return False


def fs_is_group_command(text, message=None):
    """القديمة + كل الاوامر والردود والالعاب اللي البوت بيفهمها."""
    try:
        if _fs70_orig_is_group_command(text, message):
            return True
    except TypeError:
        if _fs70_orig_is_group_command(text):
            return True
    try:
        return bool(fs70_extra_usage(text, message))
    except Exception as e:
        print(f"fsub70 usage check: {type(e).__name__}: {e}", flush=True)
        return False


# ---------------------------------------------------------------------------------------------------
# ازرار الـ inline (callback_query): نفس بوابة الاشتراك، في الخاص والجروبات
# ---------------------------------------------------------------------------------------------------
class _Fs70CallbackMessage:
    """شكل رسالة بسيط عشان fs_warn تبعت رسالة الاشتراك وتتابعها (تتقفل لما العضو يشترك)."""

    def __init__(self, client, query):
        self._client = client
        self._query = query
        self.chat = query.message.chat
        self.from_user = query.from_user
        self.text = ""
        self.caption = None
        self.id = query.message.id

    def reply(self, text, quote=True, **kwargs):
        reply_to = self._query.message.id if quote else None
        try:
            return self._client.send_message(self.chat.id, text, reply_to_message_id=reply_to, **kwargs)
        except Exception:
            if reply_to is None:
                raise
            return self._client.send_message(self.chat.id, text, **kwargs)


# ازرار قائمة التشغيل (تشغيل/ايقاف/تخطي/اعادة ...): مفيش فيها اشتراك اجباري، اي عضو يدوس عليها
# بيظهرله رد الزر الاصلي (النافذة بتاعته) زي ما كان. الاشتراك بيتطلب بس عند كتابة امر التشغيل / استخدام البوت.
FS70_CALLBACK_EXEMPT = ("jkc:", "jkyt:")


def fs70_callback_blocked(c, q):
    """بترجع True لو الضغطة اتمنعت (العضو مش مشترك او التحقق فشل)."""
    data = getattr(q, "data", None)
    if isinstance(data, bytes):
        data = data.decode("utf-8", "ignore")
    if isinstance(data, str) and data.startswith(FS70_CALLBACK_EXEMPT):
        return False
    user = getattr(q, "from_user", None)
    if not user or getattr(user, "is_bot", False) or not fs_enabled():
        return False
    try:
        missing = [] if fs_fast_ok(c, user.id) else fs_missing(c, user.id)   # العضو المؤكد حديثا: رد فوري من غير انتظار
    except Exception as e:
        print(f"fsub70 callback check: {type(e).__name__}: {e}", flush=True)
        try:
            q.answer("تعذر التحقق من الاشتراك الإجباري الآن. حاول بعد قليل.", show_alert=True)
        except Exception:
            pass
        return True
    if not missing:
        return False
    try:
        q.answer(FS70_ALERT, show_alert=True)
    except Exception as e:
        print(f"fsub70 callback alert: {type(e).__name__}: {e}", flush=True)
    # ضغطة زرار من عضو مش مشترك: التنبيه المنبثق (النافذة) بس، من غير ما يتبعت اي رسالة اشتراك جديدة في الشات.
    # رسالة الاشتراك بزرار القناة لسه بتظهر لما العضو يكتب امر للبوت (في الخاص او الجروب).
    return True


@app.on_callback_query(group=-1000000000000000002)
def fs70_callback_guard(c, q):
    if fs70_callback_blocked(c, q):
        q.stop_propagation()


# ---------------------------------------------------------------------------------------------------
# استعلامات inline (@البوت ...): العضو غير المشترك يشوف زرار "اشترك" بدل النتايج
# ---------------------------------------------------------------------------------------------------
@app.on_inline_query(group=-1000000000000000002)
def fs70_inline_guard(c, iq):
    user = getattr(iq, "from_user", None)
    if not user or getattr(user, "is_bot", False) or not fs_enabled():
        return
    try:
        missing = fs_missing(c, user.id)          # بالكاش: استعلام inline بيتبعت مع كل حرف
    except Exception as e:
        print(f"fsub70 inline check: {type(e).__name__}: {e}", flush=True)
        missing = [{"id": "?"}]
    if not missing:
        return
    try:
        iq.answer([], cache_time=0, is_personal=True,
                  switch_pm_text="اشترك في قناة البوت الاول", switch_pm_parameter="fsub")
    except Exception as e:
        print(f"fsub70 inline answer: {type(e).__name__}: {e}", flush=True)
    iq.stop_propagation()
