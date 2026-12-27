function CodexArchivedChats() {
    const {jsx, jsxs, Fragment} = n("Kkz8");
    const {useEffect, useRef, useState} = n("PsLZ");
    const scope = n("fo2r").g(n("OWtl").u);
    const dialog = useRef(null);
    const input = useRef(null);
    const seen = useRef(new Set());
    const [query, setQuery] = useState("");
    const [content, setContent] = useState(null);
    const [attempt, setAttempt] = useState(0);
    const pending = useRef(false);
    const [openedAt, setOpenedAt] = useState(0);
    const [rows, setRows] = useState([]);
    const [cursor, setCursor] = useState(null);
    const [busy, setBusy] = useState(false);
    const [message, setMessage] = useState("");
    const [retry, setRetry] = useState(false);
    const manager = () => n("Dgwo").V(scope, n("kfGJ").f);

    async function run(action, failure) {
        if (pending.current) return;
        pending.current = true;
        setBusy(true);
        setMessage("");
        try {
            await action();
        } catch {
            setMessage(failure);
        } finally {
            pending.current = false;
            setBusy(false);
        }
    }

    function load(after) {
        setRetry(true);
        return run(async () => {
            const page = await manager().sendRequest("thread/list", {
                archived: true, cursor: after, limit: 50, sortKey: "updated_at",
                useStateDbOnly: true, sourceKinds: n("xS3h").vy, modelProviders: null
            }, {coalesce: false, timeoutMs: 30000});
            if (page.nextCursor) {
                if (seen.current.has(page.nextCursor)) throw Error("Repeated cursor");
                seen.current.add(page.nextCursor);
            }
            const items = page.data.map(thread => ({
                id: thread.id,
                updatedAt: thread.updatedAt,
                title: thread.name?.trim() || "Untitled chat · " + thread.id.slice(-8)
            }));
            setRows(previous => {
                const unique = new Map((after ? previous : []).map(row => [row.id, row]));
                for (const row of items) unique.set(row.id, row);
                return [...unique.values()];
            });
            setCursor(page.nextCursor ?? null);
            setRetry(false);
        }, "Could not load archived chats.");
    }

    const term = query.trim().toLowerCase();
    const result = content?.term === term ? content : null;
    const matches = term ? rows.filter(row =>
        row.title.toLowerCase().includes(term) || result?.ids.has(row.id)) : rows;

    // Join by ID so the archive list controls ordering, visibility and restores.
    useEffect(() => {
        setContent(null);
        if (!term || !dialog.current?.open) return;
        let cancelled = false;
        const timer = setTimeout(async () => {
            const ids = new Set();
            const cursors = new Set();
            let after = null;
            try {
                do {
                    const page = await manager().sendRequest("thread/search", {
                        archived: true, searchTerm: term, cursor: after, limit: 50,
                        sortKey: "updated_at", sourceKinds: n("xS3h").vy
                    }, {coalesce: false, timeoutMs: 30000});
                    if (cancelled || !dialog.current?.open) return;
                    for (const {thread} of page.data) ids.add(thread.id);
                    after = page.nextCursor;
                    if (cursors.has(after)) throw Error("Repeated search cursor");
                    cursors.add(after);
                } while (after);
                setContent({term, ids});
            } catch {
                if (!cancelled) setContent({term, ids, failed: true});
            }
        }, 200);
        return () => {
            cancelled = true;
            clearTimeout(timer);
        };
    }, [term, attempt]);

    const searchStatus = term && !result ? "Searching archived messages…" :
        result?.failed ? "Message search incomplete." :
        term && cursor ? "Searching older chats…" :
        !matches.length && !cursor ? (term ? "No matching chats." : "No archived chats.") : "";


    // Search older pages one at a time. Clearing the input stops further requests.
    useEffect(() => {
        if (term && cursor && !busy && !retry && dialog.current?.open) load(cursor);
    }, [term, cursor, busy, retry]);

    function lastModified(seconds) {
        if (!Number.isFinite(seconds) || seconds <= 0) return null;
        const date = new Date(seconds * 1000);
        if (!Number.isFinite(date.getTime())) return null;
        const age = (openedAt - date.getTime()) / 1000;
        const units = [[365 * 86400, "y"], [30 * 86400, "mo"], [86400, "d"], [3600, "h"], [60, "m"]];
        const unit = units.find(([size]) => age >= size);
        const label = unit ? Math.floor(age / unit[0]) + unit[1] : "now";
        return jsx("time", {
            dateTime: date.toISOString(), title: "Last modified " + date.toLocaleString(),
            style: {opacity: 0.7, whiteSpace: "nowrap", fontSize: "0.9em"},
            children: label
        });
    }

    function restore(id) {
        return run(async () => {
            await manager().unarchiveConversation(n("xS3h").uL(id), {
                useAppServerPins: n("ay73")._()
            });
            setRows(previous => previous.filter(row => row.id !== id));
            setMessage("Chat restored.");
        }, "Could not confirm restore. Reopen the list to check.");
    }

    const button = "rounded-md px-2 py-1 hover:bg-token-list-hover cursor-pointer disabled:opacity-50";
    return jsxs(Fragment, {children: [
        jsx("button", {
            type: "button", title: "Archived chats", "aria-label": "Archived chats",
            "aria-haspopup": "dialog", disabled: busy, className: button,
            style: {padding: 4, color: "inherit"},
            onClick: () => {
                setOpenedAt(Date.now());
                seen.current.clear();
                setQuery("");
                dialog.current.showModal();
                input.current.focus();
                setRows([]);
                setCursor(null);
                return load(null);
            },
            children: jsx("svg", {
                width: 16, height: 16, viewBox: "0 0 24 24", fill: "none",
                stroke: "currentColor", strokeWidth: 1.7, strokeLinejoin: "round",
                "aria-hidden": true, children: jsx("path", {
                    d: "M3 4h18v5H3z M5 9v11h14V9 M9 13h6"
                })
            })
        }),
        jsxs("dialog", {
            ref: dialog, "aria-label": "Archived chats", onClose: () => setQuery(""),
            style: {
                margin: "auto", width: "min(92vw, 440px)", maxHeight: "85vh",
                padding: 14, borderRadius: 10, border: "1px solid var(--vscode-widget-border, gray)",
                background: "var(--vscode-editorWidget-background, Canvas)",
                color: "var(--vscode-editor-foreground, CanvasText)",
                boxShadow: "0 8px 36px #0005"
            },
            children: [
                jsxs("div", {className: "flex items-center justify-between", children: [
                    jsx("strong", {children: "Archived chats"}),
                    jsx("button", {type: "button", className: button,
                        onClick: () => dialog.current.close(), children: "Close"})
                ]}),
                jsx("input", {
                    ref: input, type: "search", placeholder: "Search archived titles and messages…",
                    "aria-label": "Search archived titles and messages", value: query,
                    onChange: event => {
                        if (!busy && !retry) setMessage("");
                        setQuery(event.target.value);
                    },
                    style: {
                        width: "100%", boxSizing: "border-box", padding: "5px 8px", marginTop: 8,
                        borderRadius: 4, border: "1px solid var(--vscode-input-border, transparent)",
                        background: "var(--vscode-input-background, Field)",
                        color: "var(--vscode-input-foreground, FieldText)"
                    }
                }),
                jsx("p", {style: {opacity: 0.8, marginBlock: 8},
                    children: "Click a title to restore it to your chats."}),
                jsx("div", {role: "status", children: busy ? (term && retry ? "Searching archived titles…" : "Working…") :
                    message || searchStatus}),
                result?.failed && !busy && jsx("button", {
                    type: "button", className: button, children: "Retry message search",
                    onClick: () => setAttempt(value => value + 1)
                }),
                jsx("div", {style: {maxHeight: "54vh", overflowY: "auto"},
                    children: matches.map(row => jsxs("button", {
                        type: "button", className: button, disabled: busy,
                        style: {display: "flex", alignItems: "center", gap: 12, width: "100%", textAlign: "left",
                            overflowWrap: "anywhere", paddingBlock: 7},
                        "aria-label": "Restore " + row.title, title: "Restore chat",
                        onClick: () => restore(row.id), children: [
                            jsx("span", {style: {flex: 1, minWidth: 0}, children: row.title}),
                            lastModified(row.updatedAt)
                        ]
                    }, row.id))}),
                ((cursor && !term) || retry) && !busy && jsx("button", {
                    type: "button", className: button, onClick: () => load(cursor),
                    children: retry ? "Retry" : "Load more"
                })
            ]
        })
    ]});
}
