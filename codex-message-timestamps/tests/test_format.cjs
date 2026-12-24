const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const code = fs.readFileSync(path.join(__dirname, "../patches/time.js"), "utf8");
const time = new Function("JSX_RUNTIME", "MESSAGE_TIME", "return " + code);
const runtime = {jsx: (type, props) => ({type, ...props})};
const date = new Date(2026, 9, 6, 8, 3, 5);
const label = time(runtime, date.getTime());
assert.equal(label.type, "time");
assert.equal(label.children, "08:03:05");
assert.equal(label.dateTime, date.toISOString());
assert.equal(label.title, date.toLocaleString());
assert.equal(label["data-markdown-copy"], "exclude");
for (const missing of [undefined, null, NaN, 0, -5, Infinity, 1e17]) {
    assert.equal(time(runtime, missing), null);
}
console.log("Timestamp formatting passed.");
