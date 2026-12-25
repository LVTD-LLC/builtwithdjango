import { Controller } from "@hotwired/stimulus";
import { SALT_LENGTH, encode, matches, parse, randomSalt } from "../utils/django_password";

// Passwords and hashes stay in this page: no request, no analytics property, no stored value.
export default class extends Controller {
  static targets = [
    "password", "version", "output", "generateButton", "copyButton", "status",
    "hash", "candidate", "checkButton", "checkStatus", "details",
  ];
  static values = { defaults: Array };

  connect() {
    if (!(window.crypto && window.crypto.subtle)) {
      this.generateButtonTarget.disabled = true;
      this.checkButtonTarget.disabled = true;
      const message = "This browser has no Web Crypto on this connection, so nothing was hashed. Use the Django commands below.";
      this.show(this.statusTarget, message, true);
      this.show(this.checkStatusTarget, message, true);
    }
  }

  // Stimulus 3.0 has no keydown.enter filter. isComposing: Enter is confirming IME text.
  generateOnEnter(event) {
    if (event.key !== "Enter" || event.isComposing) return;
    event.preventDefault();
    if (!this.generateButtonTarget.disabled) this.generate();
  }

  checkOnEnter(event) {
    if (event.key !== "Enter" || event.isComposing) return;
    event.preventDefault();
    if (!this.checkButtonTarget.disabled) this.check();
  }

  // A hash left on screen after an edit would belong to a different password.
  clearOutput() {
    this.outputTarget.value = "";
    this.copyButtonTarget.disabled = true;
    this.copyButtonTarget.textContent = "Copy";
    this.show(this.statusTarget, "Select Generate hash to hash this password.");
  }

  clearCheck() {
    this.detailsTarget.replaceChildren();
    this.show(this.checkStatusTarget, "Select Check hash to read this value.");
  }

  async generate() {
    const password = this.passwordTarget.value;
    const option = this.versionTarget.selectedOptions[0];
    this.clearOutput();
    if (!password) {
      this.show(this.statusTarget, "Enter a password to hash.", true);
      return;
    }

    this.setBusy(this.generateButtonTarget, true, "Hashing...");
    this.show(this.statusTarget, "Hashing in your browser...");
    try {
      const encoded = await encode(password, { salt: randomSalt(), iterations: Number(option.value) });
      if (password !== this.passwordTarget.value || option !== this.versionTarget.selectedOptions[0]) return;
      this.outputTarget.value = encoded;
      this.copyButtonTarget.disabled = false;
      const spaces = password.trim() === password ? "" : " The password starts or ends with a space, and that space counts.";
      this.show(this.statusTarget, `Hash ready, with a new random salt.${spaces}`);
      this.capture("django password hash generated", { django_version: option.dataset.version });
    } catch (error) {
      void error;
      this.show(this.statusTarget, "Your browser could not compute the hash. Use the Django commands below.", true);
      this.capture("django password hash failed");
    } finally {
      this.setBusy(this.generateButtonTarget, false, "Generate hash");
    }
  }

  async copy() {
    const encoded = this.outputTarget.value;
    if (!encoded) return;
    try {
      await navigator.clipboard.writeText(encoded);
    } catch (error) {
      void error;
      if (encoded !== this.outputTarget.value) return;
      this.outputTarget.select();
      this.show(this.statusTarget, "Could not copy automatically. The hash is selected, so copy it by hand.", true);
      return;
    }
    if (encoded !== this.outputTarget.value) return;
    this.copyButtonTarget.textContent = "Copied";
    this.show(this.statusTarget, "Hash copied.");
    this.capture("django password hash copied");
  }

  async check() {
    const parsed = parse(this.hashTarget.value);
    const candidate = this.candidateTarget.value;
    const source = this.hashTarget.value;
    this.detailsTarget.replaceChildren();

    const problem = {
      empty: "Paste a hash to read it.",
      unusable: "This starts with !, which is how Django marks an account with no usable password. No password matches it.",
      other: `This hash uses ${parsed.algorithm}. This page can only check PBKDF2 hashes, so the password was not checked. Use check_password() in your project.`,
      unrecognised: "This does not start with a hasher name Django ships. If it is a plain-text password, Django will reject the login.",
      damaged: `This starts like ${parsed.algorithm}, but part of it is missing or changed. A shell or .env file may have expanded the $ signs.`,
      "too-slow": "This hash asks for more than 10 million iterations, so it was not checked here.",
    }[parsed.kind];
    if (problem) {
      this.show(this.checkStatusTarget, problem, ["empty", "damaged", "unrecognised"].includes(parsed.kind));
      if (parsed.kind !== "empty") this.capture("django password hash checked", { result: parsed.kind });
      return;
    }

    this.describe(parsed);
    if (!candidate) {
      this.show(this.checkStatusTarget, "Hash read. Enter a password to compare with it.");
      this.capture("django password hash checked", { result: "read" });
      return;
    }

    this.setBusy(this.checkButtonTarget, true, "Checking...");
    this.show(this.checkStatusTarget, "Hashing the password in your browser...");
    try {
      const matched = await matches(candidate, parsed);
      if (source !== this.hashTarget.value || candidate !== this.candidateTarget.value) return;
      this.show(
        this.checkStatusTarget,
        matched ? "The password matches this hash." : "The password does not match this hash.",
        !matched
      );
      this.capture("django password hash checked", { result: matched ? "match" : "no match" });
    } catch (error) {
      void error;
      this.show(this.checkStatusTarget, "Your browser could not finish the check, so there is no result.", true);
      this.capture("django password hash failed");
    } finally {
      this.setBusy(this.checkButtonTarget, false, "Check hash");
    }
  }

  describe({ algorithm, iterations, salt }) {
    const versions = this.defaultsValue.filter(([, count]) => count === iterations).map(([version]) => version);
    const usual = algorithm === "pbkdf2_sha256" && versions.length
      ? `the default in Django ${versions.join(" and ")}`
      : "not the default of a Django release in the table below";
    let saltNote = "long enough for Django";
    if (salt.length < SALT_LENGTH) saltNote = `shorter than the ${SALT_LENGTH} Django uses now`;
    if (salt.length === 12) saltNote = "the length Django used before 3.2";
    [
      ["Algorithm", algorithm],
      ["Iterations", `${iterations.toLocaleString("en-US")}, ${usual}`],
      ["Salt", `${salt.length} characters, ${saltNote}`],
    ].forEach(([term, value]) => {
      const dt = document.createElement("dt");
      const dd = document.createElement("dd");
      dt.className = "font-bold";
      dt.textContent = term;
      dd.textContent = value;
      this.detailsTarget.append(dt, dd);
    });
  }

  setBusy(button, busy, label) {
    button.disabled = busy;
    button.textContent = label;
  }

  show(target, message, isError = false) {
    target.textContent = message;
    target.classList.toggle("bw-muted", !isError);
    target.classList.toggle("bw-status-error", isError);
  }

  capture(eventName, properties = {}) {
    if (window.bwdTrack) window.bwdTrack(eventName, properties);
  }
}
