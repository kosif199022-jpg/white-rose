'use strict';
// Verification script for the Essential JavaScript for React/Redux lesson.
// Every snippet is written fresh (in our own words) and must pass its assert.
const assert = require('assert');

// --- 1. Coercion: + concatenates, other operators coerce to number ---
assert.strictEqual('10' + 20, '1020');
assert.strictEqual(10 + '20', '1020');
assert.strictEqual(10 * null, 0);
assert.strictEqual('6' - 2, 4);
assert.ok(Number.isNaN('six' * 3));
assert.strictEqual(false == 0, true);          // loose equality coerces
assert.strictEqual('6' == 6, true);
assert.strictEqual('6' === 6, false);
assert.strictEqual(false == '0', true);
assert.strictEqual(false == 'false', false);
assert.strictEqual(0 == '', true);
assert.strictEqual('' == '0', false);

// --- 2. Truthy / falsy ---
assert.strictEqual(!!{}, true);
assert.strictEqual(!![], true);
assert.strictEqual(!!'', false);
assert.strictEqual(!!0, false);
assert.strictEqual(!!'0', true);
assert.strictEqual(!!'false', true);
assert.strictEqual(!!null, false);
assert.strictEqual(!!undefined, false);
assert.strictEqual(!!NaN, false);

// --- 3. Short-circuit && and || ---
assert.strictEqual(1 && 'YO!', 'YO!');
assert.strictEqual(0 && 'never evaluated', 0);
assert.strictEqual(0 || 'right', 'right');
assert.strictEqual(1 || 'right', 1);
const maybeNull = () => null;
assert.strictEqual(maybeNull() && maybeNull().toString(), null); // no throw
assert.strictEqual(maybeNull() || 'fallback', 'fallback');

// --- 4. var hoisting vs let/const block scope ---
function hoistDemo() {
  const before = typeof b; // declaration hoisted, assignment not yet
  var b = 1;
  return [before, b];
}
assert.deepStrictEqual(hoistDemo(), ['undefined', 1]);
function loopScope() {
  for (let i = 0; i < 3; i++) { /* i is block-scoped */ }
  try { return i; } catch (e) { return e.constructor.name; }
}
assert.strictEqual(loopScope(), 'ReferenceError');
const person = 'Nick';
assert.throws(() => { person = 'John'; }, TypeError); // const: no reassign

// --- 5. Closure: counter keeps private state after parent exits ---
function makeCounter() {
  let counter = 0;
  return function () { return ++counter; };
}
const c1 = makeCounter(), c2 = makeCounter();
assert.strictEqual(c1(), 1);
assert.strictEqual(c1(), 2);
assert.strictEqual(c2(), 1); // fresh lexical environment

// --- 6. Currying ---
const add = (a) => (b) => a + b;
const increment = add(1);
assert.strictEqual(increment(5), 6);
assert.strictEqual(increment(99), 100);
const prepend = (prefix) => (content) => prefix + content;
assert.strictEqual(prepend('un')('happy'), 'unhappy');

// --- 7. map / filter / reduce (collection style) ---
const users = [
  { gender: 'M', age: 20, name: 'John' },
  { gender: 'F', age: 21, name: 'Jenny' },
  { gender: 'F', age: 19, name: 'Sara' },
];
const femaleNames = users.filter((u) => u.gender === 'F').map((u) => u.name);
assert.deepStrictEqual(femaleNames, ['Jenny', 'Sara']);
const total = [1, 2, 3].map((x) => 2 * x).filter((x) => x > 2).reduce((a, c) => a + c, 0);
assert.strictEqual(total, 10);

// --- 8. Classes, extends, super; prototype underneath ---
class Car {
  constructor(brand, make) { this.brand = brand; this.make = make; }
  getDisplayName() { return `${this.brand} ${this.make}`; }
}
class AutoCar extends Car {
  getDisplayName() { return super.getDisplayName() + ' [Automatic Transmission]'; }
}
assert.strictEqual(new Car('Honda', 'Jazz').getDisplayName(), 'Honda Jazz');
assert.strictEqual(
  new AutoCar('Honda', 'Jazz').getDisplayName(),
  'Honda Jazz [Automatic Transmission]',
);
// Prototype equivalent: class is sugar over the prototype chain.
function ProtoCar(brand, make) { this.brand = brand; this.make = make; }
ProtoCar.prototype.getDisplayName = function () { return `${this.brand} ${this.make}`; };
assert.strictEqual(new ProtoCar('Honda', 'Jazz').getDisplayName(), 'Honda Jazz');

// --- 9. Immutability: spread / concat leave the original intact ---
const arr = [1, 2, 3];
const arr2 = [...arr, 4];
assert.deepStrictEqual(arr, [1, 2, 3]);
assert.deepStrictEqual(arr2, [1, 2, 3, 4]);
assert.notStrictEqual(arr, arr2);
const state = { name: 'Bob', gender: 'M' };
const action = { type: 'CHANGE_NAME', name: 'Tomy' };
function reducer(s, a) {
  if (a.type === 'CHANGE_NAME') return { ...s, name: a.name };
  return s;
}
const nextState = reducer(state, action);
assert.deepStrictEqual(nextState, { name: 'Tomy', gender: 'M' });
assert.deepStrictEqual(state, { name: 'Bob', gender: 'M' }); // original intact
assert.notStrictEqual(nextState, state); // new reference -> Redux detects change
// const does NOT mean immutable:
const ben = { name: 'Ben Solo', affiliation: 'Dark side' };
ben.affiliation = 'Light side'; // no error!
assert.strictEqual(ben.affiliation, 'Light side');

// --- 10. Event loop order: sync first, then timers in delay order ---
async function eventLoopOrder() {
  const out = [];
  await new Promise((resolve) => {
    out.push(1);
    setTimeout(() => { out.push(2); resolve(); }, 10);
    setTimeout(() => { out.push(3); }, 0);
    out.push(4);
  });
  return out;
}
eventLoopOrder().then((out) => {
  assert.deepStrictEqual(out, [1, 4, 3, 2]);

  // --- 11. Promise chain vs async/await, Promise.all parallelism ---
  function resolveAfter(x, ms) {
    return new Promise((resolve) => setTimeout(() => resolve(x), ms));
  }
  const t0 = Date.now();
  return Promise.all([resolveAfter(20, 100), resolveAfter(30, 100)])
    .then((r) => {
      assert.strictEqual(r[0] + r[1], 50);
      assert.ok(Date.now() - t0 < 180, 'parallel: ~100ms, not ~200ms');
      return (async () => {
        const a = await resolveAfter(20, 10);
        const b = await resolveAfter(30, 10);
        assert.strictEqual(a + b, 50);
      })();
    })
    .then(() => {
      // --- 12. this: implicit, explicit (call/apply/bind), arrow lexical ---
      function sayName() { return 'Hello I am ' + this.name; }
      const benObj = { name: 'Ben', sayName };
      const bobObj = { name: 'Bob', friend: benObj, sayName };
      assert.strictEqual(benObj.sayName(), 'Hello I am Ben');
      assert.strictEqual(bobObj.sayName(), 'Hello I am Bob');
      assert.strictEqual(bobObj.friend.sayName(), 'Hello I am Ben');
      function greet(isLoud) {
        return isLoud ? 'YOYOYO! I am ' + this.name + '!!!' : 'Hi, I am ' + this.name;
      }
      assert.strictEqual(greet.apply(benObj, [true]), 'YOYOYO! I am Ben!!!');
      assert.strictEqual(greet.call(benObj, false), 'Hi, I am Ben');
      assert.strictEqual(greet.bind(benObj)(true), 'YOYOYO! I am Ben!!!');
      const batman = {
        _name: 'Bruce Wayne',
        getSecretIdentity() { return this._name; },
      };
      const stealIdentity = batman.getSecretIdentity; // detached: this lost
      assert.strictEqual(stealIdentity.bind(batman)(), 'Bruce Wayne');
      // Arrow function borrows this from its enclosing scope.
      const mark = {
        name: 'Mark',
        friends: [{ name: 'Eduardo' }, { name: 'Dustin' }],
        listFriends() {
          return this.friends.map((f) => 'Hi ' + f.name + ' from ' + this.name + '!');
        },
      };
      assert.deepStrictEqual(mark.listFriends(), [
        'Hi Eduardo from Mark!',
        'Hi Dustin from Mark!',
      ]);

      // --- 13. ASI trap: return on its own line returns undefined ---
      function foo1() { return { bar: 'hello' }; }
      function foo2() {
        return
        { bar: 'hello' };
      }
      assert.deepStrictEqual(foo1(), { bar: 'hello' });
      assert.strictEqual(foo2(), undefined);

      // --- 14. Object shorthand + destructuring ---
      function onChangeName(name) {
        return { type: 'CHANGE_NAME', name }; // shorthand
      }
      assert.deepStrictEqual(onChangeName('Tomy'), { type: 'CHANGE_NAME', name: 'Tomy' });
      const inputTuple = [1, 2];
      const addTwo = ([a, b]) => a + b;
      assert.strictEqual(addTwo(inputTuple), 3);
      const o = { p: 42, q: true };
      const { p, q } = o;
      assert.strictEqual(p, 42);
      assert.strictEqual(q, true);
      const { p: foo, q: bar } = o;
      assert.strictEqual(foo, 42);
      assert.strictEqual(bar, true);

      // --- 15. IIFE + revealing module pattern (closure as encapsulation) ---
      const counter = (function () {
        let sum = 0;
        return {
          add() { sum += 1; return sum; },
          reset() { return (sum = 0); },
        };
      })();
      assert.strictEqual(counter.add(), 1);
      assert.strictEqual(counter.add(), 2);
      assert.strictEqual(counter.reset(), 0);
      assert.strictEqual(counter.sum, undefined); // private: not exposed

      console.log('ALL ASSERTIONS PASSED');
    });
});
