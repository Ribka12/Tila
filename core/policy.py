"""What to do with an image posted in a group where Tila is admin. Pure logic, no Telegram dependency.

Rules (agreed for Tila):
 1. If the poster IS the woman concerned: do nothing.
 2. A photo matching one of her PROTECTED fingerprints = a "bad" one by definition (she marked it): delete automatically, tell her.
 3. A caption that is blackmail / abuse / threat: delete automatically.
 4. Her face in some other photo: if it is explicit AND the face match is strong (FACE_STRICT) -> delete automatically and tell her;
    explicit but only a weak match, or a normal photo:
    do not touch it, ask her (only she decides: delete / hide my face / let it go).
"""
from dataclasses import dataclass, field

from . import faces, guard


@dataclass
class Decision:
    action: str = "none"                          # none | delete | ask
    reason: str = ""                              # hash | caption | explicit_face | face
    owners: dict = field(default_factory=dict)    # chat_id -> info; who to notify / ask
    possible_owner: int = 0                       # near-match (distance 11-14): tell her, touch nothing
    distance: int = 99


def decide(db, data: bytes, poster_id: int, caption: str = "", engine=None, nsfw_fn=None) -> Decision:
    d = Decision()
    v = guard.check_image(db, data)
    if v.chat_id != poster_id:
        if v.action == "delete":
            return Decision("delete", "hash", {v.chat_id: {"distance": v.distance}}, distance=v.distance)
        if v.action == "alert":
            d.possible_owner, d.distance = v.chat_id, v.distance
    if caption:
        bad, _ = guard.check_group_text(caption)
        if bad:
            return Decision("delete", "caption")
    owners = {c: i for c, i in faces.match_owners(db, data, engine).items() if c != poster_id}
    if owners:
        if nsfw_fn is not None and nsfw_fn(data):
            sure = {c: i for c, i in owners.items() if i.get("best", 0) >= faces.STRICT}
            if sure:        # explicit AND clearly her -> remove now, tell her. Only "maybe her" -> she decides, nothing is deleted.
                return Decision("delete", "explicit_face", sure, d.possible_owner, d.distance)
        return Decision("ask", "face", owners, d.possible_owner, d.distance)
    return d
