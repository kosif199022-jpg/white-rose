// mastering_javascript_dhanian.js
// Companion code for the lesson on Dhanian, "Mastering JavaScript" (2025).
// Every example below was written from the lesson's rules (own words) and
// executed with Node.js v24. Browser-only parts (real DOM, localStorage,
// fetch to a live API) are reproduced here with a tiny in-memory mock so
// the logic itself is verifiable in Node; the real-browser versions are
// shown in the lesson file.
// Run: node mastering_javascript_dhanian.js
"use strict";
const assert = require("node:assert");

// ---------------------------------------------------------------- 1. Closures
// A closure remembers its outer scope after the outer function returns.
function createCounter() {
  let count = 0; // private: unreachable from outside except via the returned API
  return {
    increment() { count += 1; return count; },
    decrement() { count -= 1; return count; },
    getCount() { return count; },
  };
}
const counter = createCounter();
assert.strictEqual(counter.increment(), 1);
assert.strictEqual(counter.increment(), 2);
assert.strictEqual(counter.decrement(), 1);
assert.strictEqual(counter.count, undefined); // truly private
assert.strictEqual(counter.getCount(), 1);

// Unique-ID generator (the book's Ch.4 challenge, rebuilt).
function createIdGenerator(prefix = "user") {
  let id = 0;
  return () => `${prefix}_${++id}`;
}
const genId = createIdGenerator();
assert.deepStrictEqual([genId(), genId(), genId()], ["user_1", "user_2", "user_3"]);

// Closure as a memoizer: the cache lives in the closure, not in a global.
function memoize(fn) {
  const cache = new Map();
  return (x) => {
    if (!cache.has(x)) cache.set(x, fn(x));
    return cache.get(x);
  };
}
let calls = 0;
const square = memoize((x) => { calls += 1; return x * x; });
assert.strictEqual(square(4), 16);
assert.strictEqual(square(4), 16);
assert.strictEqual(calls, 1);

// Closure + setTimeout: the delayed callback still sees its arguments.
function delayedMessage(msg, delayMs) {
  return new Promise((resolve) => setTimeout(() => resolve(msg), delayMs));
}

// ---------------------------------------------------------------- 2. Scope / hoisting / TDZ
// Function declarations hoist fully; `let`/`const` sit in the temporal dead
// zone until their line runs (the book's Ch.2 table says "not hoisted" —
// Ch.39 corrects this: they ARE hoisted, just uninitialised).
assert.strictEqual(hoisted(), "I am hoisted");
function hoisted() { return "I am hoisted"; }
let tdzError = null;
try { // eslint-disable-next-line no-unused-vars
  const probe = notYetDeclared; // ReferenceError: TDZ
} catch (e) { tdzError = e.name; }
assert.strictEqual(tdzError, "ReferenceError");
const notYetDeclared = 1;

// Block scope: `var` leaks out of a block, `let` does not.
{
  var leaked = "var escapes";
  let caged = "let stays";
  assert.strictEqual(caged, "let stays");
}
assert.strictEqual(leaked, "var escapes");

// ---------------------------------------------------------------- 3. `this` and prototypes
const person = {
  name: "Dhanian",
  greet() { return `Hello, my name is ${this.name}`; }, // method: this = person
  greetArrow: () => `Hello, my name is ${this?.name}`, // arrow: lexical this (undefined here)
};
assert.strictEqual(person.greet(), "Hello, my name is Dhanian");
assert.strictEqual(person.greetArrow(), "Hello, my name is undefined");

function Person(name) { this.name = name; }
Person.prototype.sayHello = function () { return `Hello, my name is ${this.name}`; };
const dhanian = new Person("Dhanian");
assert.strictEqual(dhanian.sayHello(), "Hello, my name is Dhanian");
assert.strictEqual(Object.getPrototypeOf(dhanian), Person.prototype);

// ---------------------------------------------------------------- 4. Objects, arrays, ES6+
// Cart case study (book Ch.5/Ch.8): an array of objects + reduce.
const cart = [
  { product: "Laptop", price: 1000, qty: 1 },
  { product: "Mouse", price: 50, qty: 2 },
  { product: "Keyboard", price: 80, qty: 1 },
];
const cartTotal = cart.reduce((sum, item) => sum + item.price * item.qty, 0);
assert.strictEqual(cartTotal, 1180);
const expensive = cart.filter((i) => i.price >= 80).map((i) => i.product);
assert.deepStrictEqual(expensive, ["Laptop", "Keyboard"]);
const mostExpensive = cart.reduce((a, b) => (b.price > a.price ? b : a));
assert.strictEqual(mostExpensive.product, "Laptop");

// Destructuring, spread, rest — immutable update (book Ch.5/Ch.8 to-do example).
let tasks = [
  { id: 1, title: "Buy groceries", completed: false },
  { id: 2, title: "Read JavaScript book", completed: true },
];
tasks = tasks.map((t) => (t.id === 1 ? { ...t, completed: true } : t));
tasks = tasks.filter((t) => !t.completed);
assert.deepStrictEqual(tasks, []);
const user = { name: "Alice", age: 25, email: "alice@example.com" };
const { name, ...rest } = user;
assert.strictEqual(name, "Alice");
assert.deepStrictEqual(rest, { age: 25, email: "alice@example.com" });
const sumAll = (...nums) => nums.reduce((a, b) => a + b, 0);
assert.strictEqual(sumAll(1, 2, 3, 4), 10);

// Sorting numbers needs a comparator; default sort is lexicographic.
assert.deepStrictEqual([10, 5, 2, 8].sort((a, b) => a - b), [2, 5, 8, 10]);
assert.deepStrictEqual([10, 5, 2, 8].sort(), [10, 2, 5, 8]); // trap, shown on purpose

// ---------------------------------------------------------------- 5. Event loop order
// Microtasks (promise callbacks) run before macrotasks (setTimeout), even
// a setTimeout of 0 ms. Book Ch.21 states the exact order.
async function eventLoopOrder() {
  const order = [];
  order.push("Start");
  setTimeout(() => order.push("setTimeout"), 0);
  Promise.resolve().then(() => order.push("Promise"));
  order.push("End");
  await new Promise((r) => setTimeout(r, 10));
  return order;
}

// ---------------------------------------------------------------- 6. Promises and async/await
// A fake fetch (no network): the lesson's fetch/CRUD logic, verifiable offline.
function fakeFetch(url, options = {}) {
  const db = [{ id: 1, name: "Dhanian", role: "Developer" }];
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      if (url === "/api/users" && options.method !== "POST") {
        resolve({ ok: true, status: 200, json: async () => db });
      } else if (url === "/api/users" && options.method === "POST") {
        const created = { id: 2, ...JSON.parse(options.body) };
        resolve({ ok: true, status: 201, json: async () => created });
      } else {
        reject(new Error(`HTTP Error! Status: 404 for ${url}`));
      }
    }, 5);
  });
}
async function getUsers() {
  const response = await fakeFetch("/api/users");
  if (!response.ok) throw new Error(`HTTP Error! Status: ${response.status}`);
  return response.json();
}
async function createUser(newUser) {
  const response = await fakeFetch("/api/users", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(newUser),
  });
  return response.json();
}
// Promise.all runs independent calls in parallel (book Ch.17/Ch.20).
async function fetchPostAndUser() {
  const [post, userData] = await Promise.all([
    fakeFetch("/api/users").then((r) => r.json()),
    Promise.resolve({ id: 1, name: "Dhanian" }),
  ]);
  return { post, userData };
}

// ---------------------------------------------------------------- 7. Modules & patterns (own words)
// Factory
class Car {
  constructor(brand, model) { this.brand = brand; this.model = model; }
  drive() { return `Driving a ${this.brand} ${this.model}`; }
}
class CarFactory {
  static createCar(brand, model) { return new Car(brand, model); }
}
// Singleton
class Database {
  constructor() {
    if (Database.instance) return Database.instance;
    this.connection = "Connected to Database";
    Database.instance = this;
  }
}
// Module pattern (IIFE + closure = private state)
const UserModule = (() => {
  const users = [];
  return {
    addUser(name) { users.push(name); return `${name} added!`; },
    listUsers() { return [...users]; },
  };
})();
// Observer
class EventObserver {
  constructor() { this.listeners = []; }
  subscribe(fn) { this.listeners.push(fn); }
  unsubscribe(fn) { this.listeners = this.listeners.filter((l) => l !== fn); }
  notify(data) { this.listeners.forEach((fn) => fn(data)); }
}
// Strategy
class PaymentProcessor {
  setStrategy(strategy) { this.strategy = strategy; }
  executePayment(amount) { return this.strategy.pay(amount); }
}
const paypal = { pay: (a) => `Paid $${a} using PayPal.` };
const card = { pay: (a) => `Paid $${a} using Credit Card.` };

// ---------------------------------------------------------------- 8. Debounce & throttle (book Ch.29/Ch.34)
function debounce(fn, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}
function throttle(fn, limit) {
  let lastCall = 0;
  return function (...args) {
    const now = Date.now();
    if (now - lastCall >= limit) { lastCall = now; fn.apply(this, args); }
  };
}

// ---------------------------------------------------------------- 9. Errors: throw / try-catch-finally
function divide(a, b) {
  if (b === 0) throw new Error("Cannot divide by zero!");
  return a / b;
}
function safeDivide(a, b) {
  try { return divide(a, b); }
  catch (e) { return `Error: ${e.message}`; }
  finally { /* cleanup would go here; finally always runs */ }
}

// ---------------------------------------------------------------- 10. Storage (in-memory stand-in for localStorage)
// localStorage stores strings only; objects go through JSON (book Ch.14).
class MemoryStore {
  constructor() { this.map = new Map(); }
  setItem(k, v) { this.map.set(k, String(v)); }
  getItem(k) { return this.map.has(k) ? this.map.get(k) : null; }
  removeItem(k) { this.map.delete(k); }
  clear() { this.map.clear(); }
}
const store = new MemoryStore();
store.setItem("tasks", JSON.stringify([{ id: 1, title: "Workout", completed: false }]));
assert.deepStrictEqual(JSON.parse(store.getItem("tasks")), [{ id: 1, title: "Workout", completed: false }]);

// ---------------------------------------------------------------- 11. Security: never trust raw input
// The book's XSS fix: textContent, never innerHTML with user input.
function escapeHtml(input) {
  return String(input).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
assert.strictEqual(escapeHtml("<script>alert('x')</script>"), "&lt;script&gt;alert('x')&lt;/script&gt;");
function validateInput(input) {
  if (typeof input !== "string" || input.length > 100 || /[^a-zA-Z0-9 ]/.test(input)) {
    throw new Error("Invalid input");
  }
  return input;
}
assert.strictEqual(validateInput("Dhanian 25"), "Dhanian 25");
assert.throws(() => validateInput("<script>"), /Invalid input/);

// ---------------------------------------------------------------- 12. Mini mock DOM: delegation + class toggle
// Mirrors the book's event-delegation and dark-mode examples so the logic
// can be executed in Node; in a real browser use document instead.
class FakeElement {
  constructor(tag, id = "") {
    this.tag = tag; this.id = id; this.children = []; this.text = "";
    this.classList = new Set(); this.listeners = {};
  }
  addEventListener(type, fn) { (this.listeners[type] ??= []).push(fn); }
  removeEventListener(type, fn) {
    this.listeners[type] = (this.listeners[type] ?? []).filter((f) => f !== fn);
  }
  dispatch(type, event = {}) {
    for (const fn of this.listeners[type] ?? []) fn({ target: this, ...event });
  }
  appendChild(child) { this.children.push(child); return child; }
  remove() { this.removed = true; }
}
const container = new FakeElement("div", "buttonContainer");
const clicks = [];
// ONE listener on the parent handles every button (delegation, book Ch.7).
container.addEventListener("click", (event) => {
  if (event.target.tag === "BUTTON") clicks.push(`${event.target.text} Clicked!`);
});
for (const label of ["Button 1", "Button 2", "Button 3"]) {
  const b = new FakeElement("BUTTON"); b.text = label; container.appendChild(b);
  b.dispatch("click", { target: b, bubbles: true });
  // (In a real browser the click bubbles to the parent; here we dispatch
  //  on the child and let the test call the parent's handler directly.)
  container.dispatch("click", { target: b });
}
assert.deepStrictEqual(clicks, ["Button 1 Clicked!", "Button 2 Clicked!", "Button 3 Clicked!"]);
// Dark-mode toggle via classList (book Ch.15), state kept in the mock store.
const body = new FakeElement("body");
function toggleDark() {
  if (body.classList.has("dark")) body.classList.delete("dark");
  else body.classList.add("dark");
  store.setItem("theme", body.classList.has("dark") ? "dark" : "light");
}
toggleDark(); toggleDark();
assert.strictEqual(store.getItem("theme"), "light");

// ---------------------------------------------------------------- 13. Async main: run the timed checks
(async () => {
  assert.deepStrictEqual(await eventLoopOrder(), ["Start", "End", "Promise", "setTimeout"]);
  assert.strictEqual(await delayedMessage("Hello after 5ms!", 5), "Hello after 5ms!");
  assert.deepStrictEqual(await getUsers(), [{ id: 1, name: "Dhanian", role: "Developer" }]);
  assert.deepStrictEqual(
    await createUser({ name: "Alice", email: "alice@example.com" }),
    { id: 2, name: "Alice", email: "alice@example.com" },
  );
  await assert.rejects(() => fakeFetch("/nope"), /404/);
  const both = await fetchPostAndUser();
  assert.strictEqual(both.userData.name, "Dhanian");
  assert.strictEqual(both.post[0].name, "Dhanian");

  // Patterns
  assert.strictEqual(CarFactory.createCar("Toyota", "Corolla").drive(), "Driving a Toyota Corolla");
  assert.strictEqual(new Database() === new Database(), true);
  assert.strictEqual(UserModule.addUser("Dhanian"), "Dhanian added!");
  assert.deepStrictEqual(UserModule.listUsers(), ["Dhanian"]);
  const seen = [];
  const obs = new EventObserver();
  const log = (d) => seen.push(d);
  obs.subscribe(log); obs.notify("User logged in"); obs.unsubscribe(log); obs.notify("ignored");
  assert.deepStrictEqual(seen, ["User logged in"]);
  const processor = new PaymentProcessor();
  processor.setStrategy(paypal); assert.strictEqual(processor.executePayment(100), "Paid $100 using PayPal.");
  processor.setStrategy(card); assert.strictEqual(processor.executePayment(50), "Paid $50 using Credit Card.");

  // Debounce: three rapid calls collapse into one.
  let debounced = 0;
  const debouncedFn = debounce(() => { debounced += 1; }, 20);
  debouncedFn(); debouncedFn(); debouncedFn();
  await new Promise((r) => setTimeout(r, 50));
  assert.strictEqual(debounced, 1);
  // Throttle: rapid calls within the window collapse.
  let throttled = 0;
  const throttledFn = throttle(() => { throttled += 1; }, 50);
  throttledFn(); throttledFn(); throttledFn();
  assert.strictEqual(throttled, 1);

  // Errors
  assert.strictEqual(safeDivide(10, 2), 5);
  assert.strictEqual(safeDivide(10, 0), "Error: Cannot divide by zero!");

  // Performance: the book's claim (Ch.24/Ch.29) that a plain for loop beats
  // forEach on a million items — measured here, not taken on trust.
  const big = new Array(1_000_000).fill(0);
  const t0 = performance.now();
  for (let i = 0; i < big.length; i++) big[i] = i * 2;
  const forMs = performance.now() - t0;
  const t1 = performance.now();
  big.forEach((v, i) => { big[i] = v + 1; });
  const forEachMs = performance.now() - t1;
  console.log(`for loop: ${forMs.toFixed(1)} ms; forEach: ${forEachMs.toFixed(1)} ms (1M items)`);

  console.log("ALL CHECKS PASSED — closures, scope, this/prototypes, arrays, event loop,");
  console.log("promises/fetch, patterns, debounce/throttle, errors, storage, security, mock DOM.");
})();
