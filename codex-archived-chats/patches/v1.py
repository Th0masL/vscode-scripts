"""Insert a sibling of the Settings control in the Codex header."""
from pathlib import Path

MARKER = b'id:"codex.header.settingsTooltip",defaultMessage:'
MODULE = b'jQg8(e,t,n){n.d(t,{t:()=>C});'
SLOT = b'children:[null,(0,r.jsx)(E,{...e})]'
BUTTON = b'children:[Object.keys(e).length?null:(0,r.jsx)(CodexArchivedChats,{}),(0,r.jsx)(E,{...e})]'
START = b'/* codex-archived-chats:v1 */'
END = b'/* end codex-archived-chats:v1 */'
CODE = START + b'\n' + Path(__file__).with_suffix('.js').read_bytes().replace(b'\r\n', b'\n') + END
DEPENDENCIES = (
    b'r=n("Kkz8")', b'd=n("PsLZ")', b'l=n("fo2r")', b'b=n("OWtl")',
    b'E=n("kfGJ")', b'f:()=>"local"', b'g=n("Dgwo")', b'h=n("xS3h")', b'Y=n("ay73")',
    b'g.V(m,t.hostId).unarchiveConversation(e,{useAppServerPins:Y._()})',
    b'g.V(n,e).sendRequest("thread/list",{archived:!0,cursor:',
)


def original(data):
    if START not in data:
        return data
    if data.count(START) != 1 or data.count(END) != 1 or data.count(BUTTON) != 1:
        raise ValueError("Incomplete archive patch")
    start = data.index(START)
    stop = data.index(END, start) + len(END)
    return (data[:start] + data[stop:]).replace(BUTTON, SLOT)


def detect(data):
    try:
        clean = original(data)
    except ValueError:
        return False
    if any(clean.count(x) != 1 for x in (MARKER, MODULE, SLOT)):
        return False
    header = clean[clean.index(MODULE):clean.index(MARKER)]
    return (SLOT in header and len(header) < 2000 and END not in clean
            and b'CodexArchivedChats' not in clean
            and all(dep in clean for dep in DEPENDENCIES))


def apply(clean):
    if not detect(clean) or START in clean:
        raise ValueError("Unexpected settings component")
    return clean.replace(MODULE, MODULE + CODE).replace(SLOT, BUTTON)
