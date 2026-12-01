// arrays.js: arrow functions and array iteration.  Run: node arrays.js
const show = (label, v) => console.log(label.padEnd(20) + "= " + JSON.stringify(v));

const nums  = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const words = ["pear", "fig", "banana", "kiwi", "apple", "plum"];

console.log("=== Arrow functions are anonymous functions ===");
const square = x => x * x;
const add    = (a, b) => a + b;
show("square(7)", square(7));
show("add(2, 3)", add(2, 3));
show("(x => x + 1)(41)", (x => x + 1)(41));
show("curried add", (a => b => a + b)(2)(3));

console.log("");
console.log("=== map, filter, reduce ===");
show("map squares", nums.map(n => n * n));
show("filter evens", nums.filter(n => n % 2 === 0));
show("map lengths", words.map(w => w.length));
show("upper, long only", words.filter(w => w.length > 4).map(w => w.toUpperCase()));
show("reduce sum", nums.reduce((acc, n) => acc + n, 0));
show("reduce product", nums.slice(0, 5).reduce((acc, n) => acc * n, 1));
show("reduce max", nums.reduce((a, b) => (a > b ? a : b)));
show("pipeline", nums.filter(n => n % 2 === 0).map(n => n * n).reduce((a, b) => a + b, 0));
show("map with index", words.slice(0, 3).map((w, i) => [i, w]));
show("flatMap", [[1, 2], [3], [4, 5]].flatMap(row => row));
show("pairs (nested)", [1, 2, 3].flatMap(a => ["a", "b"].map(b => [a, b])));
show("group by length", words.reduce((acc, w) => ({ ...acc, [w.length]: [...(acc[w.length] || []), w] }), {}));

console.log("");
console.log("=== some, every, find, includes ===");
show("some even?", nums.some(n => n % 2 === 0));
show("every positive?", nums.every(n => n > 0));
show("every even?", nums.every(n => n % 2 === 0));
show("some word has z?", words.some(w => w.includes("z")));
show("find first > 4", nums.find(n => n > 4));
show("findIndex 'kiwi'", words.findIndex(w => w === "kiwi"));
show("empty some/every", [[].some(x => x), [].every(x => x)]);

console.log("");
console.log("=== sort with a comparator ===");
show("default sort", [10, 9, 1, 100].sort());                 // compares as strings!
show("numeric sort", [10, 9, 1, 100].sort((a, b) => a - b));
show("by length", [...words].sort((a, b) => a.length - b.length));
show("length, then a-z", [...words].sort((a, b) => a.length - b.length || a.localeCompare(b)));
show("longest first", [...words].sort((a, b) => b.length - a.length));
const people = [{ name: "Ada", age: 36 }, { name: "Grace", age: 45 }, { name: "Alan", age: 41 }];
show("people by age", [...people].sort((a, b) => a.age - b.age).map(p => p.name));
show("youngest", people.reduce((a, b) => (a.age < b.age ? a : b)).name);

console.log("");
console.log("=== forEach, objects, Map and Set ===");
const seen = [];
words.slice(0, 3).forEach((w, i) => seen.push(`${i}:${w}`));
show("forEach pushes", seen);
show("word -> length", Object.fromEntries(words.map(w => [w, w.length])));
show("swap keys/values", Object.fromEntries(Object.entries({ a: 1, b: 2 }).map(([k, v]) => [v, k])));
show("set of lengths", [...new Set(words.map(w => w.length))].sort((a, b) => a - b));
show("first letters", [...new Set(words.map(w => w[0]))].sort());
show("zip into object", Object.fromEntries(["x", "y", "z"].map((k, i) => [k, [1, 2, 3][i]])));
show("Map entries", [...new Map(words.slice(0, 2).map(w => [w, w.length]))]);

console.log("");
console.log("=== Gotchas ===");
const bad = [];
for (var i = 0; i < 3; i++) bad.push(() => i);
show("var late binding", bad.map(f => f()));          // every closure shares one i
const good = [];
for (let j = 0; j < 3; j++) good.push(() => j);
show("let fixes it", good.map(f => f()));               // a fresh j per iteration
const makeAdder = n => x => x + n;
show("closure adder", makeAdder(5)(10));
show("dispatch table", Object.fromEntries(Object.entries({
  "+": (a, b) => a + b, "-": (a, b) => a - b, "*": (a, b) => a * b, "/": (a, b) => a / b,
}).map(([op, f]) => [op, f(6, 3)])));
show("map(parseInt) trap", ["1", "2", "3"].map(parseInt).map(String));  // parseInt gets (value, index)
show("map(Number) fine", ["1", "2", "3"].map(Number));
