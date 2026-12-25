import assert from 'node:assert/strict';
import fs from 'node:fs';
import { webcrypto } from 'node:crypto';
import { test } from 'node:test';

// CI also runs Node 18, which has no global Web Crypto.
if (!globalThis.crypto) globalThis.crypto = webcrypto;
const source = fs.readFileSync('frontend/src/utils/django_password.js', 'utf8');
const { MAX_ITERATIONS, encode, matches, parse, randomSalt } = await import(
  `data:text/javascript,${encodeURIComponent(source)}`
);

// Written by Django's own hashers; the first value is the Django version that made the hash.
const vectors = JSON.parse(fs.readFileSync('scripts/fixtures-password-hash.json', 'utf8'));

test('hashes match the ones Django writes, and a changed password does not', async () => {
  for (const [version, password, encoded] of vectors) {
    const parsed = parse(encoded);
    assert.equal(parsed.kind, 'pbkdf2', version);
    assert.equal(await encode(password, parsed), encoded);
    assert.equal(await matches(password, parsed), true);
  }
  const parsed = parse(vectors[0][2]);
  assert.equal(await matches(`${vectors[0][1]} `, parsed), false);
  assert.equal(await matches('', parsed), false);
});

test('salts have the length and alphabet Django uses and do not repeat', () => {
  const salts = new Set(Array.from({ length: 500 }, () => randomSalt()));
  assert.equal(salts.size, 500);
  for (const salt of salts) assert.match(salt, /^[A-Za-z0-9]{22}$/);
  assert.equal(new Set([...salts].join('')).size, 62);
});

test('values that cannot be checked are never treated as a hash', () => {
  const good = vectors[0][2];
  const [algorithm, iterations, salt, digest] = good.split('$');
  const kinds = {
    '': 'empty',
    '   ': 'empty',
    '!abc': 'unusable',
    'example-password': 'unrecognised',
    'a$b': 'unrecognised',
    'constructor$1$a$b': 'unrecognised',
    'argon2$argon2id$v=19$m=102400,t=2,p=8$c2FsdA$aGFzaA': 'other',
    'bcrypt_sha256$$2b$12$abc': 'other',
    'pbkdf2_sha256$500000': 'damaged',
    'pbkdf2_sha256500000/tWA8mGSSiWi6nmwaLykmV0Z4uCAgL1g=': 'damaged',
    pbkdf2_sha256: 'damaged',
    [`${algorithm}$0$${salt}$${digest}`]: 'damaged',
    [`${algorithm}$-5$${salt}$${digest}`]: 'damaged',
    [`${algorithm}$1e6$${salt}$${digest}`]: 'damaged',
    [`${algorithm}$${iterations}$$${digest}`]: 'damaged',
    [good.slice(0, -1)]: 'damaged',
    [`${good}$extra`]: 'damaged',
    [`${algorithm}$${MAX_ITERATIONS + 1}$${salt}$${digest}`]: 'too-slow',
    [`  '${good}'\n`]: 'pbkdf2',
    [`"${good}"`]: 'pbkdf2',
  };
  for (const [value, kind] of Object.entries(kinds)) assert.equal(parse(value).kind, kind, value);
});

test('the controller makes no request and puts no input in analytics', () => {
  const controller = fs.readFileSync('frontend/src/controllers/password_hash_controller.js', 'utf8');
  assert.doesNotMatch(controller, /fetch\(|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|console\./);
  const captures = controller.match(/this\.capture\([^;]+;/g);
  assert.equal(captures.length, 7);
  for (const call of captures) assert.doesNotMatch(call, /password[^ ]|candidate|encoded|source|parsed\.(salt|encoded)|\.value/);
});
