const { JSDOM } = require("jsdom"),
  assert = require("node:assert/strict");
const html = require("fs").readFileSync(
  process.argv[2] || "English-major.html",
  "utf8",
);
const [before, script] = html.split("<script>");
const dom = new JSDOM(before, {
  runScripts: "outside-only",
  beforeParse(w) {
    w.HTMLElement.prototype.scrollIntoView = () => {};
  },
});
dom.window.eval(script.split("</script>")[0]);
const doc = dom.window.document,
  el = (id) => doc.getElementById(id),
  count = () => doc.querySelectorAll("article").length;
const go = (i) => doc.querySelectorAll("nav button")[i].click();
assert.equal(count(), 12);
assert.equal(doc.querySelectorAll("pre").length, 12);
el("query").value = "Jacobs";
el("query").oninput();
assert.equal(count(), 2);
go(1);
assert.equal(count(), 14);
assert.match(el("list").textContent, /Ulysses/);
go(2);
assert.equal(count(), 40);
el("more").click();
assert.equal(count(), 80);
go(3);
assert.equal(el("result").textContent, "175 schools");
doc.querySelector('[data-domain="sjsu.edu"]').click();
assert.equal(el("school").value, "sjsu.edu");
go(4);
if (!el("more").hidden) el("more").click();
assert.match(el("list").textContent, /Warner/);
assert.match(el("list").textContent, /Hard Times/);
go(5);
assert.match(el("intro").textContent, /both syllabus and readings/);
assert.ok(count() >= 35);
go(6);
assert.match(el("list").textContent, /Contemporary Drama/);
assert.match(el("list").textContent, /Short Story/);
assert.doesNotMatch(el("list").textContent, /Passcode:\s*\d/i);
console.log("Reader checks passed");
