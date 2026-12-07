import uuid
from _thread import lock
from collections import OrderedDict

_MAX_LEN = 10
_MAX_SESSIONS = 500
_lock = lock()

_session: OrderedDict[str, list[dict[str, str]]] = OrderedDict()


def get_history(session_id: str):
    with _lock:
        return _session.get(session_id)


def save_turn(session_id, question: str, answer: str):
    with _lock:
        item = _session.pop(session_id, [])

        item += [
            {
                "role": "user",
                "content": question
            },
            {
                "role": "assistant",
                "content": answer
            }
        ]

        _session[session_id] = item[-_MAX_LEN:]

        while _MAX_SESSIONS < len(_session):
            _session.popitem(last=False)
