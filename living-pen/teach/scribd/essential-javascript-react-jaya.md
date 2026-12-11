# Lesson — Essential JavaScript for React/Redux (Tomy Jaya)

**Source:** Tomy Jaya, *Essential JavaScript for React/Redux* (pocket book / cheatsheet, 2018).
Scribd document 436167513 — https://www.scribd.com/document/436167513/the-minimum-javascript-you-should-know
**Taught as:** the JavaScript subtleties a working programmer (Java/C# background) needs before
React/Redux tutorials stop looking alien. All rules below are restated in our own words;
code examples are written fresh and verified by running them (see the companion script).

**Companion code:** `essential-javascript-react-jaya.js` (same folder) — run with `node essential-javascript-react-jaya.js`.
Verified: **ALL ASSERTIONS PASSED** with Node v24.22.1.

---

## RULES

### 0. Data types — dynamic typing is liberating and treacherous

1. **Never mix types on purpose.** `+` concatenates when either side is a string
   (`'10' + 20` → `"1020"`, and `10 + '20'` → `"1020"` too), while `-`, `*` coerce to
   numbers (`"6" - 2` → `4`, `10 * null` → `0`, `"six" * 3` → `NaN`). The rules are
   inconsistent, so don't rely on them — convert explicitly and let unit tests catch
   the rest, because there is no compiler to catch type mistakes for you.
2. **Always use `===` / `!==`, never `==` / `!=`.** Loose equality coerces and breaks
   commutativity and transitivity: `false == '0'` is `true` but `false == 'false'` is
   `false`; `0 == ''` is `true` but `'' == '0'` is `false`. Strict equality compares
   without conversion (`'6' === 6` is `false`), so it is the only predictable choice.
3. **Memorise the falsy set — there are only six.** `false`, `0`, `''`, `null`,
   `undefined`, `NaN` are falsy; *everything else* is truthy, including the traps:
   `{}` and `[]` are truthy, and so are the strings `'0'` and `'false'`. Test any value
   quickly with double negation: `!!value`.
4. **`&&` and `||` return operands, not booleans — and that is a feature.** `&&`
   returns the right operand if the left is truthy, otherwise the left operand without
   even evaluating the right (`0 && crash()` → `0`, no crash). `||` returns the left
   operand if truthy, otherwise the right. Use `x && x.render()` as a null-guard and
   `x || 'default'` for defaults — this is exactly React's conditional rendering
   (`{unreadCount > 0 && <h2>…</h2>}`) and default-prop idiom
   (`{props.label || "Default text"}`).

### 1. Scopes — `var` is function-scoped, `let`/`const` are block-scoped

5. **An undeclared assignment leaks to the global scope.** Forgetting `var`/`let`/
   `const` silently attaches the variable to `global`/`window`. It works, then leaks
   state (and possibly secrets) everywhere. `'use strict'` turns that silent leak into
   a `ReferenceError` — always use strict mode (ES modules are strict by default).
6. **Only declarations hoist, not assignments.** `var b` is moved to the top of its
   function, so reading `b` before its assignment gives `undefined`, not an error.
   Function *declarations* hoist whole (callable before their definition); function
   *expressions* do not (`var f = function…` called early → `TypeError: f is not a function`).
   Declare variables at the top of their scope and don't lean on hoisting.
7. **Ditch `var`; use `let` and `const`.** `var` ignores blocks: a `for (var i …)` loop
   leaves `i` alive (value `10`) after the loop. `let`/`const` are block-scoped, so the
   same loop throws `ReferenceError` outside it — the behaviour every other language
   teaches you to expect. `const` forbids *reassignment* (`person = "John"` throws);
   `let` allows it.
8. **Scopes nest; children see parents, and can shadow them.** An inner function reads
   its parent's variables, and declaring the same name inside creates a local copy —
   the parent's value is untouched. `let` behaves the same way, intuitively.

### 2. Functions — first-class, higher-order, closures

9. **Functions are values: pass them, return them.** A function that consumes or
   returns functions is a *higher-order function*. React's Higher-Order Component
   (a function taking a component and returning a component) is this same idea at
   component scale.
10. **Currying turns one multi-argument function into a chain of single-argument
    functions, creating reusable specialists.** `add = a => b => a + b` gives
    `increment = add(1)`, a reusable function. `prepend('un')` gives `negate`, so
    `negate('happy')` → `'unhappy'`. Currying is composition's building block.
11. **Arrow functions are a shorter spelling, not a different creature — except for
    `this` (Rule 22).** `[1,2,3].map(x => x * 2)` replaces the `function (x) { return … }`
    form; drop the braces and `return` for one-line expressions.
12. **Think in `map` / `filter` / `reduce` for collections.** `map` transforms each item,
    `filter` keeps items whose predicate is true, `reduce` folds items into one
    accumulated value. Chained, they replace loops:
    `[1,2,3].map(x => 2*x).filter(x => x > 2).reduce((a,c) => a + c, 0)` → `10`.
    In Redux this style is doubly valuable because it builds *new* arrays instead of
    mutating the old one (Rule 16).
13. **A closure is a function that still reaches its parent's scope after the parent
    has exited.** `makeCounter()` returns a function that keeps incrementing a private
    `counter`; each call to `makeCounter()` gets a *fresh* lexical environment, so two
    counters don't interfere. Closures are encapsulation — the variable is private,
    reachable only through the returned function. (Currying works *because* of
    closures.) A closure is not an arrow function; any function can be one.

### 3. Inheritance — classes are sugar over prototypes

14. **ES2015 `class` is syntactic sugar for the prototype chain, not Java-style
    classes.** `class Car { constructor(brand, make) {…} getDisplayName() {…} }`,
    `new Car('Honda', 'Jazz')`, `class AutoCar extends Car` with `super.getDisplayName()`
    to reach the parent method — the syntax mirrors Java/C#, but underneath, methods
    live on `Car.prototype` and inheritance walks the prototype chain. Knowing the
    prototype form (constructor function + `Prototype.prototype.method = …`) stops the
    Java illusion from misleading you.
15. **A React class component is just this pattern.** `class HelloComponent extends
    React.Component { render() {…} componentDidMount() {…} }` — subclassing and
    overriding a lifecycle method (`componentDidMount` runs when the component mounts)
    is exactly the `extends` + override mechanism of Rule 14.

### 4. Immutability — Redux's core assumption

16. **Redux detects change by reference (`===`), so never mutate state — return a
    new object.** `push` mutates the array in place (same reference → Redux thinks
    nothing changed); `concat` or the spread `[...arr, 4]` returns a new array and
    leaves the original intact. For objects, `Object.assign({}, old, {gender: 'M'})`
    works, but object spread is shorter: `{...state, name: action.name}`. A reducer is
    exactly that: `if (action.type === 'CHANGE_NAME') return {...state, name: action.name};
    return state;`.
17. **`const` does not mean immutable.** `const ben = {…}` forbids `ben = somethingElse`
    but happily allows `ben.affiliation = 'Light side'`. `const` protects the *binding*,
    not the *contents*. Immutability is a discipline (spread / `concat`), not a keyword.
    For very large structures, persistent-data-structure libraries (Immutable.js, Mori)
    avoid the cost of copying everything on each change.

### 5. Async — one thread, an event loop, three syntaxes

18. **JavaScript is single-threaded; asynchrony runs through the event loop.**
    Synchronous code always finishes first: `log(1); setTimeout(log 2, 1000);
    setTimeout(log 3, 0); log(4)` prints `1, 4, 3, 2` — the `0 ms` timer still waits
    behind the current synchronous block. (The book delegates the event-loop mechanics
    to Philip Roberts' talk "What the heck is the event loop anyway?" — watch it before
    trusting your intuition here.)
19. **Callbacks nest rightward into "callback hell"; Promises flatten downward.**
    Nested `$.ajax({success: … $.ajax({success: …})})` indents like a Christmas tree.
    `fetch(url).then(r => r.json()).then(result => fetch(…)).then(…)` chains
    top-to-bottom because each `.then` returns a new Promise. Remember `fetch` needs an
    explicit `.json()` call to read the body.
20. **`async`/`await` is Promises with sequential-looking syntax — and it is still
    Promises underneath.** `const a = await resolveAfter(20); const b = await
    resolveAfter(30); return a + b;` reads like synchronous code, but `async` wraps the
    return in a Promise and `await` waits for resolution. Sequential awaits run
    sequentially (2 s for two 1 s waits); for parallelism, start both first and await
    them together: `await Promise.all([resolveAfter(20), resolveAfter(30)])` (~1 s).
    Learn Promises anyway — most React articles still use them.

### 6. Modules — four eras, one current answer

21. **Module history in one line: IIFE → CommonJS → AMD → ES modules.**
    *IIFE* `(function(){ … })()` used function scope to hide variables before modules
    existed; the *revealing module pattern* returns an object exposing only chosen
    functions while state stays private in a closure. *CommonJS* (Node) uses
    `module.exports` / `exports` to expose and `require('./mod1')` to import.
    *AMD* (`define(…)`) added async loading for browsers but lost to bundlers.
    *ES2015 modules* are the current standard: one `export default` per module
    (importable under any name), any number of *named* exports (`export const pi = 3.14`,
    imported with mandatory braces and matching names: `import { pi } from './Constants'`,
    rename with `as`: `import { e as euler }`), wildcard with `import * as constants
    from './Constants'`, and mixed default+named exactly as React does it:
    `import React, { Component } from 'react'`.

### 7. Quirks & features — `this`, ASI, shorthand, destructuring

22. **`this` has four binding rules — check which one applies before guessing.**
    (a) *Implicit/dot binding:* `obj.method()` binds `this` to the object left of the
    dot — and the *last* dot wins (`bob.friend.sayName()` → `this` is `friend`, not `bob`).
    (b) *`new` binding:* `new Car(…)` gives the new instance its own `this`.
    (c) *Explicit binding:* `fn.call(obj, …)`, `fn.apply(obj, [args])` (array of
    arguments — "a for array"), `fn.bind(obj)` (returns a new function, doesn't call it).
    Detaching a method loses `this`: `const steal = batman.getSecretIdentity; steal()`
    fails, but `steal.bind(batman)()` returns `'Bruce Wayne'`.
    (d) *Global binding:* a bare call binds `this` to `window` (browser) / `global`
    (Node) — in strict mode it is `undefined` instead.
23. **Arrow functions have no `this` of their own — they borrow the enclosing scope's.**
    Inside `listFriends()`, a `function (friend) {…}` callback loses `this` (it is
    `undefined`), while `(friend) => this.greetFriend(friend.name)` keeps it. The old
    workarounds — `const self = this`, or `.bind(this)` — still appear in older code,
    and the inner-IIFE quiz proves the point: `this` is `undefined` inside a nested
    plain function, while the captured `self` still reads the outer object.
24. **Automatic Semicolon Insertion punishes `return` on its own line.** `return { bar:
    "hello" }` on the next line is read as `return;` followed by dead code — the
    function returns `undefined`. Always put the opening brace on the same line as
    `return` (K&R style). Modern linters flag this, but the rule is worth knowing.
25. **Object property shorthand and destructuring remove the repetition.**
    `{ func1, var1 }` means `{ func1: func1, var1: var1 }` — perfect for Redux action
    creators: `return { type: 'CHANGE_NAME', name }`. Destructuring unpacks in one
    line: `const { p, q } = o`, rename with `const { p: foo } = o`, and destructure
    parameters directly: `function addTwo([a, b]) { return a + b; }`.

---

## KNOWLEDGE

- **The book's premise:** aimed at a working programmer (Java/C# background, last JS
  was a jQuery validation script in 2008) whose team is adopting React/Redux. It is a
  *cheatsheet*, not a language course — it assumes conditionals, loops, data types and
  basic JS/JSON, and covers only the subtleties that make React/Redux tutorials look alien.
- **Chapter map (0–8):** 0 Data Types · 1 Scopes · 2 Functions · 3 Inheritance ·
  4 Immutability · 5 Async · 6 Module · 7 Language Quirks & Features · 8 Epilogue.
  (Chapter numbering starts at 0 — "as array starts with index 0".)
- **Why immutability matters only with Redux:** JS is single-threaded, so immutability
  isn't about thread safety here — it's about Redux's `===` reference check on the
  state tree. Same reference = assumed unchanged.
- **Why classes exist in JS at all:** prototypes are the real mechanism; ES2015 classes
  were added as sugar so class-background developers could adopt JS. Experts cited
  (Douglas Crockford) dislike them for hiding the prototype mechanics — but React's
  official guide uses classes, so the pragmatic path is to learn both.
- **Promise as a monad:** the book notes in passing that a Promise is a monad — `.then`
  flattens a Promise-of-a-Promise with a single call, the same flattening idea as
  monadic `bind`. Its epilogue points onward to functional programming (Brian Lonsdorf's
  *Mostly Adequate Guide to Functional Programming*), Redux courses by Dan Abramov and
  Cory House, *JavaScript: The Good Parts*, *Understanding ES6*, *Eloquent JavaScript*,
  and Vue.js / React Native as next steps.
- **The event loop is outsourced:** Chapter 5 does not explain the event loop itself —
  it requires watching Philip Roberts' talk first, then quizzes the reader on timer order.
- **Meta-note from the author:** most examples are aggregated from online sources
  (notably MDN), credited in the book's References; the author's stated value is as
  "aggregator and communicator".

## CODE

All snippets below are written fresh for this lesson and executed in Node v24.22.1
(full runnable file: `essential-javascript-react-jaya.js` — every block below is covered
by an assertion there, and the run printed `ALL ASSERTIONS PASSED`).

```js
// Coercion traps — verify, don't memorise
'10' + 20;      // "1020"  (+ concatenates when a string is present)
'6' - 2;        // 4       (- coerces to number)
'6' == 6;       // true    (loose: coerces)
'6' === 6;      // false   (strict: no coercion — always use this)
false == '0';   // true    // false == 'false' is false — incoherent, avoid ==

// Truthy / falsy — only six falsy values
!!{}; !![];     // true, true (empty object/array are truthy!)
!!''; !!0;      // false, false
!!'0'; !!'false'; // true, true (non-empty strings are truthy)

// Short-circuit idioms (React's conditional rendering / defaults)
const user = null;
user && user.name;            // null — no throw
user || 'Guest';              // 'Guest'
const unread = 3;
unread > 0 && 'You have 3 unread messages.'; // the message string

// Hoisting vs block scope
function demo() {
  console.log(typeof b); // 'undefined' — declaration hoisted, assignment not
  var b = 1;
}
for (let i = 0; i < 3; i++) { /* i lives only here */ }
// i; // ReferenceError outside the loop

// Closure — private state that survives its parent
function makeCounter() {
  let counter = 0;
  return function () { return ++counter; };
}
const c1 = makeCounter(), c2 = makeCounter();
c1(); c1(); // 1, 2
c2();       // 1 — fresh lexical environment

// Currying — reusable specialists
const add = (a) => (b) => a + b;
const increment = add(1);
increment(5);   // 6
const prepend = (prefix) => (content) => prefix + content;
prepend('un')('happy'); // 'unhappy'

// map / filter / reduce
const users = [
  { gender: 'M', age: 20, name: 'John' },
  { gender: 'F', age: 21, name: 'Jenny' },
];
users.filter((u) => u.gender === 'F').map((u) => u.name); // ['Jenny']
[1, 2, 3].map((x) => 2 * x).filter((x) => x > 2)
  .reduce((acc, cur) => acc + cur, 0); // 10

// Classes are sugar over prototypes
class Car {
  constructor(brand, make) { this.brand = brand; this.make = make; }
  getDisplayName() { return `${this.brand} ${this.make}`; }
}
class AutoCar extends Car {
  getDisplayName() { return super.getDisplayName() + ' [Automatic Transmission]'; }
}
new AutoCar('Honda', 'Jazz').getDisplayName();
// 'Honda Jazz [Automatic Transmission]'

// Immutability — the Redux reducer shape
const state = { name: 'Bob', gender: 'M' };
function reducer(s, action) {
  if (action.type === 'CHANGE_NAME') return { ...s, name: action.name };
  return s;
}
reducer(state, { type: 'CHANGE_NAME', name: 'Tomy' });
// { name: 'Tomy', gender: 'M' } — and `state` itself is untouched
const ben = { affiliation: 'Dark side' };
ben.affiliation = 'Light side'; // allowed! const !== immutable

// Event loop — sync first, timers in delay order
(function () {
  console.log(1);
  setTimeout(() => console.log(2), 1000);
  setTimeout(() => console.log(3), 0);
  console.log(4);
})(); // prints 1, 4, 3, 2

// Async: sequential awaits vs Promise.all
function resolveAfter(x, ms) {
  return new Promise((resolve) => setTimeout(() => resolve(x), ms));
}
async function addSeq() {
  const a = await resolveAfter(20, 100);
  const b = await resolveAfter(30, 100);
  return a + b; // ~200 ms
}
async function addPar() {
  const [a, b] = await Promise.all([resolveAfter(20, 100), resolveAfter(30, 100)]);
  return a + b; // ~100 ms
}

// this: four bindings + arrow-function borrowing
function sayName() { return 'Hello I am ' + this.name; }
const benObj = { name: 'Ben', sayName };
benObj.sayName();              // 'Hello I am Ben' (dot binding)
sayName.call(benObj);          // same, explicit
sayName.bind(benObj)();        // same, bound function
const mark = {
  name: 'Mark',
  friends: [{ name: 'Eduardo' }, { name: 'Dustin' }],
  listFriends() {
    // arrow fn borrows this from listFriends; a plain function() would lose it
    return this.friends.map((f) => 'Hi ' + f.name + ' from ' + this.name + '!');
  },
};

// ASI trap
function foo1() { return { bar: 'hello' }; }       // { bar: 'hello' }
function foo2() {
  return
  { bar: 'hello' };                                // undefined!
}

// Shorthand + destructuring
function onChangeName(name) {
  return { type: 'CHANGE_NAME', name };            // property shorthand
}
const addTwo = ([a, b]) => a + b;
addTwo([1, 2]); // 3
const { p, q } = { p: 42, q: true };               // p = 42, q = true

// Revealing module pattern — closure as encapsulation
const counter = (function () {
  let sum = 0;
  return {
    add() { sum += 1; return sum; },
    reset() { return (sum = 0); },
  };
})();
counter.add(); // 1 — `sum` itself is unreachable from outside
```

---

## EXERCISES

1. **Coercion prediction.** Without running it, predict each result, then check in Node:
   `'5' + 3`, `'5' - 3`, `true + 1`, `null + 1`, `undefined + 1`, `[] + []`, `[] + {}`,
   `{} + []`. Which ones surprised you, and what rule explains each?
2. **Equality audit.** Write a function `looseVsStrict(a, b)` that returns
   `{ loose: a == b, strict: a === b }` and test it on `('0', 0)`, `(0, false)`,
   `('', false)`, `(null, undefined)`, `(NaN, NaN)`. Explain why `NaN === NaN` is
   `false` and how `Number.isNaN` fixes the check.
3. **Truthy table.** Build an array of 12 values (including `{}`, `[]`, `'0'`, `'false'`,
   `0`, `-0`, `''`, `null`, `undefined`, `NaN`, `Infinity`, `document`-free `0n` if your
   runtime supports BigInt) and print each value's `!!value`. Which result would most
   likely cause a bug in a React `{items.length && <List/>}` guard, and why?
   (Hint: what does `0` render?)
4. **Hoisting trace.** Predict the exact output (including the error) of:
   ```js
   printMe();
   function printMe() {
     console.log(a); console.log(b); var b = 1; console.log(b); console.log(c);
     var a = 0;
   }
   ```
   Then rewrite `printMe` with `let`/`const` so the same lines throw at the first use
   of an undeclared variable (temporal dead zone) instead of printing `undefined`.
5. **Currying workshop.** Write `curriedMultiply(a)(b)(c)` returning `a * b * c`, then
   build `double`, `triple` and `timesTen` from it. Then write a curried `prepend`
   and use it to make `negate` (`'un'`), `redo` (`'re'`) and `pre` (`'pre'`) functions
   and apply each to `'do'`, `'happy'`, `'view'`.
6. **Collection pipeline.** Given
   `const todos = [{id:1, text:'a', done:false}, {id:2, text:'b', done:true},
   {id:3, text:'c', done:false}]`, use only `filter`/`map`/`reduce` (no loops, no
   mutation) to produce: (a) the texts of pending todos, (b) the count of done todos,
   (c) a new array with todo `id: 1` marked done — original array untouched.
7. **Closure bank.** Implement `makeBank(initial)` returning `{ deposit(n), withdraw(n),
   balance() }` where the balance is private (unreachable from outside). Create two
   accounts and prove their balances are independent. Then explain in one sentence why
   this is the same mechanism as the revealing module pattern.
8. **Immutable reducer.** Write a reducer for a shopping cart state
   `{ items: [{id, qty}] }` handling `ADD_ITEM`, `REMOVE_ITEM` (by id) and `SET_QTY`
   (by id) using only spread/`filter`/`map` — never `push`, `splice` or direct
   assignment. After each dispatch, assert the previous state object is unchanged
   (deep-equal to its pre-dispatch snapshot) and the new state is a different reference.
9. **Async ordering + parallelism.** (a) Predict then verify the print order of:
   `console.log('A'); setTimeout(() => console.log('B'), 0);
   Promise.resolve().then(() => console.log('C')); console.log('D');`
   (b) Write `fetchTwo` that starts two 500 ms "requests" (simulated with
   `setTimeout`-based Promises) and resolves with their sum in ~500 ms, not ~1000 ms.
   Explain why sequential `await`s would take twice as long.
10. **`this` rescue.** Given
    ```js
    const team = {
      name: 'Red Rose',
      members: ['Aya', 'Omar'],
      shout() {
        this.members.forEach(function (m) { console.log(this.name + ': ' + m); });
      },
    };
    team.shout();
    ```
    it fails (or prints `undefined`). Fix it three ways — (1) `const self = this`,
    (2) an arrow function, (3) `.bind(this)` — and state which fix you would use in a
    React class component's event handler and why (hint: what happens on every render
    if you bind inline in JSX?).

---

## HONESTY NOTES

- **What was actually read:** the full extracted text of the Scribd document
  (2,801 lines as served by Scribd's page text), covering the introduction, all nine
  chapters (0 Data Types, 1 Scopes, 2 Functions, 3 Inheritance, 4 Immutability,
  5 Async, 6 Module, 7 Language Quirks & Features, 8 Epilogue) and the book's
  "Where to Go From Here" reading list. No page images / thumbnails were needed —
  the fetch returned real instructional text on the first attempt.
- **What was NOT fully readable in the fetch:** Scribd's text extraction strips some
  identifiers inside code samples (shown as `[Link]` placeholders — e.g. `console.log`
  calls, `this.name` references, some variable names) and garbles a few snippets
  (notably the book's curried-`add` example and one `import {* as …}` line). Where the
  extraction was mangled, the lesson's code was written fresh from the *idea* and
  verified by execution, not copied from the garbled text.
- **Corrections made deliberately (not copied blindly):** the book's wildcard-import
  example as extracted reads `import {* as constants} from './Constants'` — that
  syntax is invalid JavaScript; the correct form used in this lesson is
  `import * as constants from './Constants'`. The book's curried-`add` example was
  also garbled in extraction; the lesson's `add = (a) => (b) => a + b` is the correct
  form and is assertion-verified.
- **External dependencies in the book not verified here:** Chapter 5's event-loop
  explanation is delegated to Philip Roberts' video (not watched); the weather example
  uses the MetaWeather API (`metaweather.com`) and jQuery `$.ajax` — the lesson
  verifies the same async *patterns* with local timer-based Promises instead of live
  network calls.
- **No verbatim copying:** rules, explanations and exercises are restated in our own
  words; short code idioms (`'6' === 6`, `[...arr, 4]`, `{...state, name}`) are the
  standard forms the book itself teaches and are reproduced only as minimal examples.
