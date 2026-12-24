(ms => {
    if (!Number.isFinite(ms) || ms <= 0 || ms > 8640000000000000) return null;
    const date = new Date(ms);
    return JSX_RUNTIME.jsx("time", {
        "data-markdown-copy": "exclude",
        className: "text-xs text-tertiary select-none",
        dateTime: date.toISOString(),
        title: date.toLocaleString(),
        children: date.toTimeString().slice(0, 8)
    });
})(MESSAGE_TIME)
