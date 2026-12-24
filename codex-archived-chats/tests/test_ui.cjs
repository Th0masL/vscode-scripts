// Exercise the component with a minimal hook harness and a fake Codex manager.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const hooks = [];
let i, fail = true;
const restored = [];
const updatedAt = 1700000000;
const manager = {
    async sendRequest(method, options) {
        assert.equal(method, "thread/list");
        assert.equal(options.archived, true);
        if (!options.cursor) return {
            data: [{id: "a", name: "First", updatedAt, preview: "SECRET"}], nextCursor: "more"
        };
        return {data: [{id: "b", name: null, preview: "SECRET", updatedAt}, {id: "c", name: "Missing"}]};
    },
    async unarchiveConversation(id) {
        if (fail) throw Error("offline");
        restored.push(id);
    }
};
function jsx(type, props) {return {type, props};}
function useState(value) {
    const index = i++;
    if (index >= hooks.length) hooks.push(value);
    return [hooks[index], next => {
        hooks[index] = typeof next === "function" ? next(hooks[index]) : next;
    }];
}
const modules = {
    Kkz8: {jsx, jsxs: jsx, Fragment: "fragment"},
    PsLZ: {useState, useRef: value => useState({current: value})[0]},
    fo2r: {g: () => ({})}, OWtl: {}, Dgwo: {V: (_, host) => {assert.equal(host, "local"); return manager;}},
    kfGJ: {f: "local"}, xS3h: {nV: "cloud", uL: id => id}, ay73: {_: () => false}
};
function requireMock(key) {return modules[key] || {};}
async function main() {
    let component;
    if (process.argv[2]) {
        const bundle = await import(require("node:url").pathToFileURL(process.argv[2]));
        const exports = {};
        requireMock.d = (target, defs) => {target.t = defs.t();};
        modules.tB0X = {c: () => []};
        modules.MrQ5 = {m: {}};
        modules.Nwp9 = {m: () => {}};
        bundle.__webpack_modules__.jQg8({}, exports, requireMock);
        component = exports.t({}).props.children[0].type;
    } else {
        const code = fs.readFileSync(path.join(__dirname, "../patches/v1.js"), "utf8");
        component = new Function("n", code + "\nreturn CodexArchivedChats;")(requireMock);
    }
    function render() {
        i = 0;
        const buttons = new Map();
        function walk(node) {
            if (Array.isArray(node)) return node.forEach(walk);
            if (!node?.props) return;
            if (node.type === "dialog") node.props.ref.current = {showModal() {}, close() {}};
            if (node.type === "button") buttons.set(node.props["aria-label"] || node.props.children, node.props);
            walk(node.props.children);
        }
        const tree = component();
        assert(!JSON.stringify(tree).includes("SECRET"));
        walk(tree);
        return buttons;
    }
    const now = Date.now;
    let elapsed = 300;
    Date.now = () => (updatedAt + elapsed) * 1000;
    try {
        const time = title => render().get("Restore " + title).children[1];
        await render().get("Archived chats").onClick();
        assert.equal(time("First").props.children, "5m");
        assert.equal(time("First").props.title, "Last modified " + new Date(updatedAt * 1000).toLocaleString());
        elapsed = 7200;
        await render().get("Load more").onClick();
        assert.equal(time("First").props.children, "5m");
        assert.equal(time("Untitled chat · b").props.children, "5m");
        assert.equal(time("Missing"), null);
        render().get("Close").onClick();
        await render().get("Archived chats").onClick();
        assert.equal(time("First").props.children, "2h");
        await render().get("Load more").onClick();
    } finally {
        Date.now = now;
    }
    assert(render().has("Restore Untitled chat · b"));
    await render().get("Restore First").onClick();
    assert(render().has("Restore First"));
    fail = false;
    const click = render().get("Restore First").onClick;
    await Promise.all([click(), click()]);
    assert.deepEqual(restored, ["a"]);
    assert(!render().has("Restore First"));
    console.log("Archive button, pagination, titles, failed restore and single-click restore passed.");
}
main().catch(error => {console.error(error); process.exitCode = 1;});
