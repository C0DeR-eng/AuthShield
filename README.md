# AuthShield - Secure Authentication & Brute-Force Defense System

AuthShield is an educational, production-focused authentication application built with Flask and SQLite. Developed as a cybersecurity portfolio project, it demonstrates defense-in-depth principles for web application security, including server-authoritative rate limiting, password complexity enforcement, PBKDF2 hashing, and protection against common web vulnerabilities.

---

## 🎯 Task Objective

The objective of AuthShield is to implement a robust, secure authentication system that mitigates common online attacks such as credential stuffing, dictionary attacks, brute-force attempts, session fixation, and account enumeration, while providing a clean, responsive UI.

---

## ✨ Features & Security Architecture

### Core Features
* **User Registration**: Secure account creation with client-side and server-side validation.
* **User Login**: Multi-stage credential verification with explicit loading feedback.
* **Authenticated Dashboard**: Protected route accessible exclusively to active user sessions.
* **Secure Session Termination**: Clean session invalidation on logout.

### Security Controls
* **PBKDF2 Password Hashing**: Passwords stored using `pbkdf2:sha256` salted hashing. Passwords are never stored or logged in plaintext.
* **Server-Side Brute-Force Lockout**: State-based tracking (`failed_attempts`, `locked_until`) stored in the database. Client-side modifications cannot bypass security checks.
* **Account Enumeration Defense**: Consistent generic error responses (`Invalid username or password.`) across failed login attempts.
* **Session Fixation Defense**: Full session clearing (`session.clear()`) executed prior to authenticating a session.
* **Session Hardening**: Cookies configured with `HttpOnly` and `SameSite=Lax` attributes to mitigate XSS-based cookie theft and CSRF attacks.

---

## 🛡️ Brute-Force Protection Mechanism

The brute-force mitigation engine operates strictly on the server:

1. **Threshold**: `MAX_FAILED_ATTEMPTS = 5`
2. **Lockout Duration**: `LOCKOUT_DURATION_MINUTES = 15`
3. **Execution Flow**:
   * On login request, locate user record.
   * If `locked_until` is set and active (`now < locked_until`), reject attempt immediately and return remaining duration.
   * If `locked_until` has passed, automatically reset `failed_attempts` to `0` and clear `locked_until`.
   * Verify password hash:
     * **Success**: Reset counter, update `last_login`, assign session ID.
     * **Failure**: Increment `failed_attempts`. If threshold reached, set `locked_until = UTC_NOW + 15 minutes`.

---

## 🔑 Password Hashing Explanation

AuthShield uses Werkzeug’s implementation of **PBKDF2 (Password-Based Key Derivation Function 2)** combined with **SHA-256**. 

* **Salting**: A unique random salt is generated for every user during registration to neutralize precomputed Rainbow Table attacks.
* **Key Stretching**: Iterative hashing increases the computational workload required to test individual passwords, slowing down offline GPU-based dictionary attacks.

---

## 🛠️ Technology Stack

* **Backend**: Python 3.x, Flask, Flask-SQLAlchemy
* **Database**: SQLite3
* **Security & Cryptography**: Werkzeug Security (`generate_password_hash`, `check_password_hash`)
* **Frontend**: HTML5, CSS3, JavaScript (Vanilla ES6), FontAwesome 6

---

## 🚀 Installation & Local Setup

### Prerequisites
* Python 3.8+ installed on your system.

### 1. Clone or Navigate to Project
```bash
cd AuthShield