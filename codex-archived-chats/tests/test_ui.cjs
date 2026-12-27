// Exercise the component with a minimal hook harness and a fake Codex manager.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const hooks = [];
let i, fail = true, search, status, effects, release;
const waitForSearch = () => new Promise(resolve => setTimeout(resolve, 250));
function useEffect(callback, deps) {
    const index = i++;
    const old = hooks[index];
    if (old && deps.every((value, j) => value === old.deps[j])) return;
    effects.push(() => {
        old?.cleanup?.();
        hooks[index] = {deps, cleanup: callback()};
    });
}
const dialog = {open: false, showModal() {this.open = true;}, close() {this.open = false;}};
const restored = [];
const updatedAt = 1700000000;
const manager = {
    async sendRequest(method, options) {
        if (method === "thread/search") {
            assert.equal(options.archived, true);
            const hit = id => ({thread: {id}, snippet: "SECRET"});
            if (options.searchTerm === "slow") {
                await new Promise(resolve => {release = resolve;});
                return {data: [hit("a")]};
            }
            if (options.searchTerm === "first" && fail) throw Error("offline");
            if (options.searchTerm !== "body") return {data: []};
            if (!options.cursor) return {data: [hit("outside")], nextCursor: "second"};
            assert.equal(options.cursor, "second");
            return {data: [hit("c"), hit("c")]};
        }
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
    PsLZ: {useEffect, useState, useRef: value => useState({current: value})[0]},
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
        effects = [];
        const buttons = new Map();
        function walk(node) {
            if (Array.isArray(node)) return node.forEach(walk);
            if (!node?.props) return;
            if (node.type === "dialog") node.props.ref.current = dialog;
            if (node.type === "input") {
                search = node.props;
                search.ref.current = {focus() {}};
            }
            if (node.props.role === "status") status = node.props.children;
            if (node.type === "button") buttons.set(node.props["aria-label"] || node.props.children, node.props);
            walk(node.props.children);
        }
        const tree = component();
        assert(!JSON.stringify(tree).includes("SECRET"));
        walk(tree);
        effects.forEach(run => run());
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
    await render().get("Archived chats").onClick();
    function type(value) {
        search.onChange({target: {value}});
        return render();
    }
    assert(!type("  IsSiN ").has("Restore First"));
    await new Promise(resolve => setImmediate(resolve));
    assert(render().has("Restore Missing"));
    assert(!render().has("Restore Untitled chat · b"));
    assert(!type("secret").has("Restore First"));
    await waitForSearch();
    render();
    assert.equal(status, "No matching chats.");
    type("slow");
    await waitForSearch();
    type(" BoDy ");
    await waitForSearch();
    assert(render().has("Restore Missing"));
    release();
    await new Promise(resolve => setImmediate(resolve));
    assert(render().has("Restore Missing"));
    assert(!render().has("Restore First"));
    assert(!render().has("Restore Untitled chat · b"));
    assert(type("").has("Restore Untitled chat · b"));
    type("first");
    await waitForSearch();
    assert(render().has("Retry message search"));
    assert(render().has("Restore First"));
    fail = false;
    render().get("Retry message search").onClick();
    render();
    await waitForSearch();
    assert(!render().has("Retry message search"));
    fail = true;
    render().get("Close").onClick();
    await render().get("Archived chats").onClick();
    render();
    assert.equal(search.value, "");
    assert(type("FIRST").has("Restore First"));
    await new Promise(resolve => setImmediate(resolve));
    await render().get("Restore First").onClick();
    assert(render().has("Restore First"));
    fail = false;
    const click = render().get("Restore First").onClick;
    await Promise.all([click(), click()]);
    assert.deepEqual(restored, ["a"]);
    assert(!render().has("Restore First"));
    console.log("Archive title and message search, pagination, titles, failed restore and single-click restore passed.");
}
main().catch(error => {console.error(error); process.exitCode = 1;});
