// Django-compatible PBKDF2 password hashes, computed with the browser's Web Crypto.
// Mirrors PBKDF2PasswordHasher in django/contrib/auth/hashers.py.

export const SALT_LENGTH = 22; // 22 characters from 62 carry at least 128 bits, as in Django.
export const MAX_ITERATIONS = 10000000;

const SALT_ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
const PBKDF2 = {
  pbkdf2_sha256: { hash: "SHA-256", bytes: 32 },
  pbkdf2_sha1: { hash: "SHA-1", bytes: 20 },
};
const OTHER_ALGORITHMS = ["argon2", "bcrypt_sha256", "bcrypt", "scrypt", "md5", "sha1"];

export function randomSalt(length = SALT_LENGTH) {
  // Drop bytes above the largest multiple of 62 so every character is equally likely.
  const limit = 256 - (256 % SALT_ALPHABET.length);
  let salt = "";
  while (salt.length < length) {
    for (const byte of crypto.getRandomValues(new Uint8Array(length * 2))) {
      if (byte < limit && salt.length < length) salt += SALT_ALPHABET[byte % SALT_ALPHABET.length];
    }
  }
  return salt;
}

export async function encode(password, { salt, iterations, algorithm = "pbkdf2_sha256" }) {
  const { hash, bytes } = PBKDF2[algorithm];
  const text = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", text.encode(password), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits(
    { name: "PBKDF2", hash, salt: text.encode(salt), iterations },
    key,
    bytes * 8
  );
  const digest = btoa(String.fromCharCode(...new Uint8Array(bits)));
  return `${algorithm}$${iterations}$${salt}$${digest}`;
}

// Returns { kind }: empty, unusable, other, unrecognised, damaged, too-slow or pbkdf2.
export function parse(value) {
  const encoded = value.trim().replace(/^(["'])(.*)\1$/, "$2");
  if (!encoded) return { kind: "empty" };
  if (encoded.startsWith("!")) return { kind: "unusable" };

  const algorithm = encoded.split("$", 1)[0];
  if (encoded.includes("$") && OTHER_ALGORITHMS.includes(algorithm)) return { kind: "other", algorithm };
  // A shell that expanded the $ signs leaves pbkdf2_sha256500000/tWA8..., with no separators.
  const prefix = /^pbkdf2_sha(256|1)/.exec(encoded);
  if (prefix && (algorithm !== prefix[0] || !encoded.includes("$"))) return { kind: "damaged", algorithm: prefix[0] };
  if (!encoded.includes("$") || !Object.hasOwn(PBKDF2, algorithm)) return { kind: "unrecognised" };

  const parts = encoded.split("$");
  const [, rounds, salt, digest] = parts;
  const digestLength = 4 * Math.ceil(PBKDF2[algorithm].bytes / 3);
  if (
    parts.length !== 4 ||
    !/^[1-9]\d*$/.test(rounds) ||
    !salt ||
    digest.length !== digestLength ||
    !/^[A-Za-z0-9+/]+={0,2}$/.test(digest)
  ) {
    return { kind: "damaged", algorithm };
  }
  const iterations = Number(rounds);
  if (iterations > MAX_ITERATIONS) return { kind: "too-slow", algorithm, iterations };
  return { kind: "pbkdf2", algorithm, iterations, salt, encoded };
}

export async function matches(password, parsed) {
  return (await encode(password, parsed)) === parsed.encoded;
}
