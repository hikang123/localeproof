// Optional offline smoke tests. Run with Node 18+.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const html = fs.readFileSync(__dirname + "/demo.html", "utf8");
const script = html.split("<script>")[1].split("</script>")[0];
const elements = new Map();
const fields = [{}, {}];
const document = {
  querySelectorAll: name => name === "textarea" ? fields : [],
  querySelector(name) {
    if (!elements.has(name)) elements.set(name, {replaceChildren(){}, append(){}});
    return elements.get(name);
  },
  createElement: () => ({append(){}})
};
const app = new Function("document", script + ";return {catalog,check,tokens,get:()=>rows}")(document);
assert.deepEqual(app.get().map(r=>r.kind), ["placeholder","missing","blank"]);
document.querySelector("#fixed").onclick();
assert.equal(app.get().length, 0);
assert.throws(()=>app.catalog('{"x":"a","x":"b"}'), /Duplicate/);
assert.throws(()=>app.catalog('{"x":[]}'));
assert.equal(app.tokens("%s %d %%"),"%s %d");
assert.equal(app.check(new Map(),app.catalog('{"a":"x"}'),true)[0].kind,"extra");
assert.equal(app.catalog('{"a/b":{"~":"x"}}').get("/a~1b/~0"),"x");
console.log("Demo checks passed");
