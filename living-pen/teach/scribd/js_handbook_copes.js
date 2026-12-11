// Verification script for the JS Handbook lesson (Flavio Copes).
// Every assertion below encodes a rule taught in the lesson; run with:
//   node js_handbook_copes.js   (must print ALL CHECKS PASSED)
'use strict';
const assert = require('node:assert');

// --- const / let, reassignment, const objects mutate ---
const a = 0;
assert.throws(() => { a = 1; }, TypeError);
let b = 0; b = 1; assert.strictEqual(b, 1);
const arr = [1, 2]; arr.push(3); assert.deepStrictEqual(arr, [1, 2, 3]);

// --- dynamic typing: same variable, different types ---
let v = 'hello'; assert.strictEqual(typeof v, 'string');
v = 12; assert.strictEqual(typeof v, 'number');

// --- operators: + overload, division by zero, remainder ---
assert.strictEqual(1 + 2, 3);
assert.strictEqual('three' + 1, 'three1');
assert.strictEqual(20 / 7, 2.857142857142857);
assert.strictEqual(1 / 0, Infinity);
assert.strictEqual(-1 / 0, -Infinity);
assert.ok(Number.isNaN(1 % 0));
assert.strictEqual(20 % 7, 6);
assert.strictEqual(2 ** 8, 256);
assert.strictEqual(1 * 2 + ((5 / 2) % 2), 2.5); // precedence example from ch. 11

// --- strict vs loose equality ---
assert.strictEqual(2 === '2', false);
assert.strictEqual(2 == '2', true); // loose == coerces: avoid it
assert.strictEqual(2 !== '2', true);
assert.strictEqual(2 >= 1, true);

// --- truthiness in conditionals ---
assert.strictEqual(Boolean(0), false);
assert.strictEqual(Boolean(''), false);
assert.strictEqual(Boolean('x'), true);
assert.strictEqual(Boolean(42), true);

// --- arrays ---
const list = [1, 'Flavio', ['a', 'b']];
assert.strictEqual(list[0], 1);
assert.strictEqual(list.length, 3);
const m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]];
assert.strictEqual(m[0][0], 1); assert.strictEqual(m[2][0], 7);
const filled = Array(12).fill(0); assert.strictEqual(filled.length, 12);
const p = [1, 2, 3]; p.push(4); assert.deepStrictEqual(p, [1, 2, 3, 4]);
p.pop(); p.unshift(0); assert.deepStrictEqual(p, [0, 1, 2, 3]);
p.shift(); assert.deepStrictEqual(p, [1, 2, 3]);
assert.deepStrictEqual([...[1, 2], ...[3, 4]], [1, 2, 3, 4]);
assert.deepStrictEqual([1, 2].concat([3, 4]), [1, 2, 3, 4]);
const users = [{ id: 1 }, { id: 3 }, { id: 3 }];
assert.strictEqual(users.find((x) => x.id === 3).id, 3);
assert.strictEqual(users.findIndex((x) => x.id === 3), 1);
assert.strictEqual(users.findIndex((x) => x.id === 99), -1); // NOT undefined (book errs here)
assert.strictEqual([1, 2, 3].includes(2), true);
const trunc = [1, 2, 3]; trunc.length = 2; assert.deepStrictEqual(trunc, [1, 2]);

// --- strings & template literals ---
assert.strictEqual('Flavio'.length, 6);
assert.strictEqual(''.length, 0);
assert.strictEqual('A ' + 'string', 'A string');
const name = 'Flavio';
assert.strictEqual(`My name is ${name}`, 'My name is Flavio');
assert.strictEqual(`something ${1 + 2 + 3}`, 'something 6');
assert.strictEqual(`Hey\nthis\nstring\nis awesome!`.split('\n').length, 4);

// --- loops ---
let sum = 0; for (let i = 0; i < 3; i++) sum += i; assert.strictEqual(sum, 3);
let w = 0, wi = 0; while (wi < 3) { w += wi; wi++; } assert.strictEqual(w, 3);
let dw = 0; do { dw++; } while (dw < 0); assert.strictEqual(dw, 1); // do..while runs once
const seen = []; for (const x of ['a', 'b', 'c']) seen.push(x);
assert.deepStrictEqual(seen, ['a', 'b', 'c']);

// --- functions: defaults, missing args, single return, destructuring ---
function getData(color = 'black', age = 25) { return [color, age]; }
assert.deepStrictEqual(getData(), ['black', 25]);
assert.deepStrictEqual(getData('green'), ['green', 25]);
function noReturn() {}
assert.strictEqual(noReturn(), undefined);
function pair() { return ['Flavio', 37]; }
const [n, age] = pair(); assert.strictEqual(n, 'Flavio'); assert.strictEqual(age, 37);
const add = (x, y) => x + y; assert.strictEqual(add(2, 3), 5);

// --- objects: reference vs value, dot/bracket, delete, nesting ---
let ageV = 36; const myAge = ageV; ageV = 37; assert.strictEqual(myAge, 36); // primitives by value
const car = { color: 'blue', brand: 'Ford' };
const other = car; other.color = 'yellow'; assert.strictEqual(car.color, 'yellow'); // objects by reference
assert.strictEqual(car['color'], 'yellow');
car.model = 'Fiesta'; assert.strictEqual(car.model, 'Fiesta');
delete car.model; assert.strictEqual(car.model, undefined);
assert.strictEqual(car.missing, undefined);
const nested = { brand: { name: 'Ford' } };
assert.strictEqual(nested.brand.name, 'Ford');
assert.strictEqual(nested['brand']['name'], 'Ford');

// --- this: regular method sees it, arrow method does not ---
const car2 = {
  brand: 'Ford', model: 'Fiesta',
  start() { return `Started, ${this.brand} ${this.model}`; },
};
assert.strictEqual(car2.start(), 'Started, Ford Fiesta');

// --- classes, constructor, static, inheritance, super ---
class Person {
  constructor(name) { this.name = name; }
  hello() { return 'Hello, I am ' + this.name + '.'; }
  static genericHello() { return 'Hello'; }
}
const flavio = new Person('flavio');
assert.strictEqual(flavio.hello(), 'Hello, I am flavio.');
assert.strictEqual(Person.genericHello(), 'Hello');
assert.ok(flavio instanceof Person);
class Programmer extends Person {
  hello() { return super.hello() + ' I am also a programmer.'; }
}
assert.strictEqual(new Programmer('flavio').hello(), 'Hello, I am flavio. I am also a programmer.');

// --- scope: var is function-scoped + hoisted, let/const are block-scoped ---
function varLeaks() {
  if (true) { var data = 'some data'; }
  return data; // works: var escapes the block
}
assert.strictEqual(varLeaks(), 'some data');
function letDoesNotLeak() {
  if (true) { let data = 'some data'; }
  try { return data; } catch (e) { return e.constructor.name; }
}
assert.strictEqual(letDoesNotLeak(), 'ReferenceError');
function loopVar() { for (var i = 0; i < 10; i++) {} return i; }
assert.strictEqual(loopVar(), 10);
function loopLet() {
  for (let i = 0; i < 10; i++) {}
  try { return i; } catch (e) { return e.constructor.name; }
}
assert.strictEqual(loopLet(), 'ReferenceError');

// --- async: callback order, promise, async/await ---
(async () => {
  const order = [];
  order.push('before');
  setTimeout(() => order.push('inside'), 10);
  order.push('after');
  const getDataAsync = () => new Promise((resolve) => setTimeout(() => resolve('some data'), 10));
  const data = await getDataAsync();
  assert.strictEqual(data, 'some data');
  const ok = await new Promise((resolve, reject) => { const success = true; success ? resolve('ok') : reject(new Error('x')); });
  assert.strictEqual(ok, 'ok');
  await new Promise((resolve, reject) => { const success = false; success ? resolve('ok') : reject('this error occurred'); })
    .then(() => { throw new Error('should not resolve'); })
    .catch((err) => { assert.strictEqual(err, 'this error occurred'); });
  await new Promise((r) => setTimeout(r, 30)); // let the timer fire
  assert.deepStrictEqual(order, ['before', 'after', 'inside']);
  console.log('ALL CHECKS PASSED');
})();
