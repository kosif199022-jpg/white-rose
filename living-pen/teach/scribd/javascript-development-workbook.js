// Verification script for the lesson
// "The JavaScript Development Workbook" (Mark Lassoff, 2023)
// All examples are re-implementations in our own words of the book's
// exercises, written to be runnable under Node. DOM parts are tested
// against a tiny fake DOM (see section 8) because Node has no browser DOM.
"use strict";
const assert = require("assert");

// ---- 1. Variables, coercion, strict equality ----
let myNumber = 42;
const myString = "Hello, world!";
assert.strictEqual("5" + 3, "53");          // + coerces number to string
assert.strictEqual("5" - 3, 2);             // - coerces string to number
assert.strictEqual(Number("7") + 5, 12);
assert.strictEqual(String(true), "true");
assert.strictEqual(5 === "5", false);
assert.strictEqual(5 == "5", true);         // loose equality coerces — avoid
assert.strictEqual(typeof null, "object");   // famous quirk
assert.strictEqual(typeof undefined, "undefined");
assert.ok(Number.isNaN(0 / 0));

// ---- 2. Calculator (book Ex. 4.1/4.7) + grade converter (Ex. 3.2) ----
function calculator(a, b, op) {
  switch (op) {
    case "+": return a + b;
    case "-": return a - b;
    case "*": return a * b;
    case "/": return a / b;
    default: return "Invalid operator";
  }
}
assert.strictEqual(calculator(10, 5, "+"), 15);
assert.strictEqual(calculator(10, 5, "-"), 5);
assert.strictEqual(calculator(10, 5, "*"), 50);
assert.strictEqual(calculator(10, 5, "/"), 2);
assert.strictEqual(calculator(10, 5, "%"), "Invalid operator");

function letterGrade(score) {
  switch (true) {
    case score >= 90 && score <= 100: return "A";
    case score >= 80: return "B";
    case score >= 70: return "C";
    case score >= 60: return "D";
    default: return "F";
  }
}
assert.deepStrictEqual([95, 85, 75, 65, 40].map(letterGrade),
  ["A", "B", "C", "D", "F"]);
assert.strictEqual(letterGrade(90), "A");
assert.strictEqual(letterGrade(59), "F");

// ---- 3. Loops: FizzBuzz, first even (break), skip negatives (continue) ----
function fizzBuzz(n) {
  const out = [];
  for (let i = 1; i <= n; i++) {
    if (i % 15 === 0) out.push("FizzBuzz");
    else if (i % 3 === 0) out.push("Fizz");
    else if (i % 5 === 0) out.push("Buzz");
    else out.push(i);
  }
  return out;
}
assert.deepStrictEqual(fizzBuzz(15).slice(0, 5), [1, 2, "Fizz", 4, "Buzz"]);
assert.strictEqual(fizzBuzz(15)[14], "FizzBuzz");

function firstEven(arr) {
  for (const n of arr) { if (n % 2 === 0) return n; }
  return undefined;
}
assert.strictEqual(firstEven([3, 7, 12, 5, 9]), 12);
assert.strictEqual(firstEven([1, 3, 5]), undefined);
assert.deepStrictEqual([-1, 5, -3, 8, 2].filter((n) => n >= 0), [5, 8, 2]);

// do/while runs at least once even when the condition starts false
let runs = 0;
do { runs++; } while (false);
assert.strictEqual(runs, 1);

// ---- 4. Functions: longest word, reverse, vowels, defaults, rest, arrows ----
function findLongestWord(str) {
  let max = 0;
  for (const w of str.split(" ")) if (w.length > max) max = w.length;
  return max;
}
assert.strictEqual(findLongestWord("the quick brown fox"), 5);
assert.strictEqual(findLongestWord(""), 0);

function reverseString(str) {
  let out = "";
  for (let i = str.length - 1; i >= 0; i--) out += str[i];
  return out;
}
assert.strictEqual(reverseString("hello"), "olleh");
assert.strictEqual(reverseString(""), "");

function countVowels(str) {
  let count = 0;
  for (const ch of str) if ("aeiouAEIOU".includes(ch)) count++;
  return count;
}
assert.strictEqual(countVowels("Hello World"), 3);

const greet = (name = "friend") => `Hello, ${name}!`;
assert.strictEqual(greet(), "Hello, friend!");
assert.strictEqual(greet("Alice"), "Hello, Alice!");
const sumAll = (...nums) => nums.reduce((a, b) => a + b, 0);
assert.strictEqual(sumAll(1, 2, 3, 4), 10);
assert.strictEqual(sumAll(), 0);

// Closure: private counter (book's closure pattern)
function makeCounter() {
  let count = 0;
  return {
    increment() { return ++count; },
    value() { return count; },
  };
}
const c = makeCounter();
assert.strictEqual(c.increment(), 1);
assert.strictEqual(c.increment(), 2);
assert.strictEqual(c.value(), 2);
assert.strictEqual(c.count, undefined); // private: not reachable

// ---- 5. Arrays: methods + map/filter/reduce, off-by-one trap ----
const fruits = ["apple", "banana", "cherry"];
fruits.push("orange");
assert.deepStrictEqual(fruits, ["apple", "banana", "cherry", "orange"]);
assert.strictEqual(fruits.pop(), "orange");
fruits.unshift("pear");
assert.strictEqual(fruits.shift(), "pear");
assert.deepStrictEqual(fruits, ["apple", "banana", "cherry"]);
const spliced = [...fruits];
spliced.splice(1, 1, "mango", "kiwi");
assert.deepStrictEqual(spliced, ["apple", "mango", "kiwi", "cherry"]);
assert.deepStrictEqual(fruits.slice(0, 2), ["apple", "banana"]); // non-mutating
assert.strictEqual(fruits.indexOf("banana"), 1);
assert.strictEqual(fruits.includes("grape"), false);
assert.strictEqual(["a", "b"].join("-"), "a-b");
assert.deepStrictEqual("a,b,c".split(","), ["a", "b", "c"]);

const nums = [1, 2, 3, 4, 5];
assert.deepStrictEqual(nums.map((n) => n * n), [1, 4, 9, 16, 25]);
assert.deepStrictEqual(nums.filter((n) => n % 2 === 0), [2, 4]);
assert.strictEqual(nums.reduce((a, b) => a + b, 0), 15);
assert.strictEqual([1, 2, 3][4], undefined); // out-of-range read: undefined, no throw
const grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]];
assert.strictEqual(grid[1][2], 6);
grid[1][2] = 42;
assert.strictEqual(grid[1][2], 42);

// Book Ex. 7.1 bug: `i <= arr.length` reads arr[length] === undefined,
// so the sum becomes NaN. The fix is `<`.
function calculateSumBuggy(arr) {
  let sum = 0;
  for (let i = 0; i <= arr.length; i++) sum += arr[i];
  return sum;
}
function calculateSum(arr) {
  let sum = 0;
  for (let i = 0; i < arr.length; i++) sum += arr[i];
  return sum;
}
assert.ok(Number.isNaN(calculateSumBuggy([1, 2, 3, 4, 5])));
assert.strictEqual(calculateSum([1, 2, 3, 4, 5]), 15);

// ---- 6. Objects, prototypes, classes (book's Vehicle example) ----
const person = { name: "John", age: 30, hobbies: ["reading", "running"] };
assert.deepStrictEqual(Object.keys(person), ["name", "age", "hobbies"]);
person.job = "software engineer";
assert.strictEqual(person.job, "software engineer");
assert.strictEqual(person.hobbies[1], "running");

class Vehicle {
  constructor(make, model, year) {
    this.make = make; this.model = model; this.year = year;
  }
  start() { return `${this.make} ${this.model} started.`; }
}
class Ambulance extends Vehicle {
  constructor(make, model, year) { super(make, model, year); this.siren = true; }
  start() { return `${super.start()} Siren on.`; }
}
class Bus extends Vehicle {
  constructor(make, model, year, seats) {
    super(make, model, year); this.seats = seats;
  }
}
const amb = new Ambulance("Ford", "Transit", 2022);
const bus = new Bus("Mercedes", "Sprinter", 2021, 20);
assert.strictEqual(amb.start(), "Ford Transit started. Siren on.");
assert.strictEqual(amb instanceof Vehicle, true);
assert.strictEqual(bus.seats, 20);
assert.strictEqual(bus.start(), "Mercedes Sprinter started.");

// ---- 7. Errors: divide with try/catch/finally (book Ex. 7.2) ----
function divide(a, b) {
  try {
    if (b === 0) throw new Error("Cannot divide by zero!");
    return a / b;
  } catch (error) {
    return null;
  } finally {
    // always runs — cleanup/logging goes here
  }
}
assert.strictEqual(divide(10, 5), 2);
assert.strictEqual(divide(10, 0), null);
let finallyRan = false;
try { throw new TypeError("boom"); } catch (e) {
  assert.strictEqual(e instanceof TypeError, true);
} finally { finallyRan = true; }
assert.strictEqual(finallyRan, true);

// ---- 8. DOM (fake DOM — Node has no browser DOM; logic identical to book Ex. 8.9/8.10) ----
function makeFakeElement(id) {
  const listeners = {};
  return {
    id, textContent: "", style: {}, width: 100, height: 100,
    addEventListener(type, fn) { (listeners[type] ??= []).push(fn); },
    click(event = {}) { (listeners.click ?? []).forEach((fn) => fn({ ...event, target: this })); },
  };
}
const fakeDocument = {
  _els: {},
  getElementById(id) { return this._els[id] ??= makeFakeElement(id); },
};
let counter = 0;
const counterBtn = fakeDocument.getElementById("counterBtn");
counterBtn.addEventListener("click", (event) => {
  counter += 1;
  event.target.textContent = String(counter);
});
counterBtn.click(); counterBtn.click(); counterBtn.click();
assert.strictEqual(counter, 3);
assert.strictEqual(counterBtn.textContent, "3");
// Event object: shiftKey decides enlarge vs shrink (book Ex. 8.10)
const img = fakeDocument.getElementById("pic1");
img.addEventListener("click", (event) => {
  if (event.shiftKey) { img.width = 100; img.height = 100; }
  else { img.width = 200; img.height = 200; }
});
img.click({ shiftKey: false });
assert.deepStrictEqual([img.width, img.height], [200, 200]);
img.click({ shiftKey: true });
assert.deepStrictEqual([img.width, img.height], [100, 100]);

// ---- 9. Async: callback -> promise chain -> async/await (mocked fetch) ----
function add(a, b, callback) { callback(a + b); }
let logged = null;
add(5, 10, (sum) => { logged = `The sum is ${sum}.`; });
assert.strictEqual(logged, "The sum is 15.");

const fakeFetch = (url) => Promise.resolve({
  ok: true, status: 200,
  json: () => Promise.resolve({ city: "Seattle", tempC: 14, condition: "Cloudy" }),
});
async function getWeather(city) {
  const response = await fakeFetch(`https://api.example.com/weather?q=${city}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}
async function main() {
  // Promise chain (book p.151 pattern)
  const chained = await new Promise((resolve) =>
    setTimeout(() => resolve("Hello"), 10))
    .then((data) => `${data} World`);
  assert.strictEqual(chained, "Hello World");

  // Rejection + catch
  const failed = await Promise.reject(new Error("Error occurred"))
    .catch((e) => e.message);
  assert.strictEqual(failed, "Error occurred");

  // Promise.all runs fetches in parallel
  const [w1, w2] = await Promise.all([getWeather("Seattle"), getWeather("London")]);
  assert.strictEqual(w1.tempC, 14);
  assert.strictEqual(w2.city, "Seattle"); // mock returns same payload

  // async/await error handling with try/catch
  let caught = null;
  try {
    await (async () => { throw new Error("Division by zero"); })();
  } catch (e) { caught = e.message; }
  assert.strictEqual(caught, "Division by zero");

  // Random quote picker (book Ex. 5.6 / Project: Random Quote Generator)
  const quotes = ["Code is poetry.", "Simplicity is the soul of efficiency.",
    "First, solve the problem. Then, write the code.", "Talk is cheap. Show me the code.",
    "Programs must be written for people to read.", "Make it work, make it right, make it fast.",
    "Debugging is twice as hard as writing the code.", "The best error message is the one that never shows up.",
    "JavaScript is the language of the web.", "Learn by doing."];
  assert.strictEqual(quotes.length, 10);
  const pick = quotes[Math.floor(Math.random() * quotes.length)];
  assert.ok(quotes.includes(pick));

  // To-do list core logic (book Project: To Do List) — pure data, no DOM
  const todos = [];
  const addTodo = (text) => todos.push({ text, done: false });
  const toggleTodo = (i) => { todos[i].done = !todos[i].done; };
  addTodo("Learn let vs const"); addTodo("Write FizzBuzz"); toggleTodo(0);
  assert.deepStrictEqual(todos, [
    { text: "Learn let vs const", done: true },
    { text: "Write FizzBuzz", done: false },
  ]);
  assert.deepStrictEqual(todos.filter((t) => !t.done).map((t) => t.text),
    ["Write FizzBuzz"]);

  console.log("ALL CHECKS PASSED");
}
main().catch((e) => { console.error("FAILED:", e); process.exit(1); });
