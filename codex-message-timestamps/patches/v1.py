"""Show recorded times outside the hover-only controls on message rows."""
from pathlib import Path

MARKERS = {
    "user": b'group/user-message flex w-full flex-col',
    "assistant": b'"data-completed-response-item":',
}


def clock(runtime, value):
    template = Path(__file__).with_name("time.js").read_bytes().strip().replace(b"\r\n", b"\n")
    return template.replace(b"JSX_RUNTIME", runtime).replace(b"MESSAGE_TIME", value)


# Each row needs one more React compiler cache slot so the visible label
# refreshes when Codex fills in timing metadata after rendering the text.
EDITS = {
    "user": [
        (b'ep=(0,i.c)(181),{message:ef', b'ep=(0,i.c)(182),{message:ef'),
        (b'(0,s.jsx)(F.J,{className:"me-1.5 browser:me-2",sentAtMs:ek})', b'null'),
        (b'ep[179]!==eu?(em=', b'ep[179]!==eu||ep[181]!==ek?(em='),
        (b'className:eo,children:[ea,er,eu]}),ep[175]=',
         b'className:eo,children:[ea,er,eu,' + clock(b's', b'ek') + b']}),ep[181]=ek,ep[175]='),
    ],
    "assistant": [
        (b'sentAtMs:nF,threadId:eR', b'sentAtMs:null,threadId:eR'),
        (b'eb=(0,i.c)(251),{item:ej', b'eb=(0,i.c)(252),{item:ej'),
        (b'eb[249]!==ey?(ew=', b'eb[249]!==ey||eb[251]!==ej?(ew='),
        (b'children:[eo,ed,em,nV,ep,ef,eh,eg,ev,ey]}),eb[235]=',
         b'children:[eo,ed,em,nV,ep,ef,eh,eg,ev,ey,'
         + clock(b'a', b'nF ?? (nP == null ? ej.sourceStartedAtMs : null)')
         + b']}),eb[251]=ej,eb[235]='),
    ],
}

GUARDS = {
    "user": (b'sentAtMs:ek,collapsedLineCount:', b'em=(0,s.jsxs)(tD,'),
    "assistant": (b'updateSentAtMs:nP,actionRowSentAtMs:nF', b'ew=(0,a.jsxs)(nI,'),
}


def detect(files):
    return set(files) == set(MARKERS) and all(
        data.count(MARKERS[role]) == 1
        and all(guard in data for guard in GUARDS[role])
        and all(data.count(before) == 1 for before, _ in EDITS[role])
        for role, data in files.items()
    )


def apply(role, clean):
    for before, after in EDITS[role]:
        if clean.count(before) != 1:
            raise ValueError(f"Unrecognized {role} renderer")
        clean = clean.replace(before, after)
    return clean
