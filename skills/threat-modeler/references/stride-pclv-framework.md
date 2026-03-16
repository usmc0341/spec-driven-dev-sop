# STRIDE-PCLV Framework Reference

## Table of Contents
1. [Core STRIDE Categories](#core-stride)
2. [Extended PCLV Categories](#extended-pclv)
3. [Threat Examples by System Type](#threat-examples)
4. [Security Properties Mapping](#security-properties)

---

## Core STRIDE Categories {#core-stride}

### S — Spoofing
**Security Property Violated:** Authenticity
**Definition:** An attacker impersonates another user, system, or component to gain unauthorized access or trust.

**Common Threat Patterns:**
- Credential theft (phishing, brute force, credential stuffing)
- Token forgery (JWT manipulation, session hijacking)
- Certificate spoofing (man-in-the-middle, rogue CA)
- Device identity forgery (MAC spoofing, serial number cloning)
- API key theft or reuse across environments
- DNS spoofing redirecting traffic to malicious endpoints

**Key Questions to Ask:**
- How does each component prove its identity to others?
- What happens if an authentication token is stolen or forged?
- Are there any unauthenticated interfaces?
- Can one tenant impersonate another?

---

### T — Tampering
**Security Property Violated:** Integrity
**Definition:** Unauthorized modification of data, code, configuration, or system state.

**Common Threat Patterns:**
- API parameter manipulation (IDOR, mass assignment)
- Database injection (SQL, NoSQL, LDAP)
- Configuration file modification
- Binary patching or code injection
- Man-in-the-middle data modification
- Log tampering to cover tracks
- Firmware image modification

**Key Questions to Ask:**
- Where does data enter the system and how is it validated?
- Can data be modified in transit between components?
- Who can modify configuration, and is it audited?
- Are code and data integrity verified (checksums, signatures)?

---

### R — Repudiation
**Security Property Violated:** Non-repudiation
**Definition:** A user or system performs an action and later denies it, with no way to prove otherwise.

**Common Threat Patterns:**
- Insufficient audit logging (actions not recorded)
- Mutable logs (attacker modifies or deletes log entries)
- Lack of transaction signing or non-repudiation controls
- Missing user attribution on critical actions
- Clock skew enabling timeline manipulation
- Unsigned API calls with no request tracing

**Key Questions to Ask:**
- Are all security-relevant actions logged with actor identity and timestamp?
- Are logs stored immutably (append-only, shipped to separate system)?
- Can an admin deny they performed a destructive action?
- Is there a chain of custody for data modifications?

---

### I — Information Disclosure
**Security Property Violated:** Confidentiality
**Definition:** Sensitive data is exposed to unauthorized parties through any channel.

**Common Threat Patterns:**
- Verbose error messages exposing internals (stack traces, DB schemas)
- IDOR vulnerabilities leaking other users'/tenants' data
- Unencrypted data at rest or in transit
- Side-channel leakage (timing attacks, cache analysis)
- Metadata exposure (HTTP headers, API responses with extra fields)
- Debug endpoints left enabled in production
- Backup files accessible via web server
- Telemetry/analytics collecting more data than intended

**Key Questions to Ask:**
- What data is classified as sensitive, and where does it live?
- Is all sensitive data encrypted at rest and in transit?
- Do API responses include only necessary fields?
- Are error messages sanitized for production?
- Could timing differences reveal sensitive information?

---

### D — Denial of Service
**Security Property Violated:** Availability
**Definition:** Making a system or service unavailable to its legitimate users.

**Common Threat Patterns:**
- Resource exhaustion (CPU, memory, disk, network bandwidth)
- Algorithmic complexity attacks (ReDoS, hash collision)
- API rate limit bypass or absence
- Single points of failure (no redundancy)
- Cascading failures (one component takes down others)
- Lock/deadlock exploitation
- Storage flooding (log injection, unbounded uploads)

**Key Questions to Ask:**
- Are there rate limits on all external-facing interfaces?
- What happens when a dependency becomes unavailable?
- Can one tenant's usage affect another's performance?
- Are there circuit breakers and graceful degradation mechanisms?
- What's the recovery time if the system goes down?

---

### E — Elevation of Privilege
**Security Property Violated:** Authorization
**Definition:** An attacker gains capabilities beyond what they're authorized to have.

**Common Threat Patterns:**
- Vertical privilege escalation (user becomes admin)
- Horizontal privilege escalation (user accesses another user's data)
- RBAC misconfigurations or overly broad permissions
- JWT claim manipulation to elevate roles
- Kernel exploitation (user-space to kernel-space)
- Container escape (container to host)
- Insecure deserialization leading to code execution
- Path traversal to access restricted files

**Key Questions to Ask:**
- Is authorization checked on every request, not just the UI?
- Can a user modify their own role/permissions?
- Are there default accounts with elevated privileges?
- Is the principle of least privilege enforced across all layers?

---

## Extended PCLV Categories {#extended-pclv}

### P — Physical Compromise
**Security Property Violated:** Physical Integrity / Tamper Resistance
**Definition:** Attacks requiring physical access to hardware or exploiting physical characteristics of the system.

**Applicability:** Firmware, embedded systems, IoT, on-prem servers, thick clients on shared machines, any system where an attacker could physically touch the hardware.

**Common Threat Patterns:**
- Debug port exploitation (JTAG, SWD, UART console access)
- Side-channel attacks (power analysis, electromagnetic emanation, timing)
- Fault injection (voltage glitching, clock manipulation, laser fault injection)
- Cold boot attacks (extracting keys from RAM)
- Physical theft of device or storage media
- Evil maid attacks (tamper with unattended hardware)
- Bus sniffing (SPI, I2C, PCIe interception)
- Hardware implants or modifications

**Key Questions to Ask:**
- Is the hardware physically accessible to untrusted parties?
- Are debug interfaces disabled or protected in production?
- Is there tamper detection/response (e.g., zeroization on case open)?
- Are cryptographic keys stored in hardware security modules?
- Is the PCB layout designed to resist probing?

---

### C — Supply Chain
**Security Property Violated:** Provenance / Trust Chain Integrity
**Definition:** Compromises introduced through the supply chain — third-party code, hardware components, build tools, or distribution channels.

**Applicability:** Virtually all systems. Especially critical for: firmware (component sourcing), thick clients (dependency management), SaaS (container images, CI/CD pipeline), any system with third-party dependencies.

**Common Threat Patterns:**
- Compromised open-source dependency (typosquatting, maintainer takeover)
- Malicious SDK or library update
- Compromised build pipeline (CI/CD injection)
- Tampered firmware images in distribution
- Hardware component substitution (counterfeit chips)
- Compromised container base images
- Dependency confusion attacks (internal vs public package names)
- Compromised code signing keys

**Key Questions to Ask:**
- How are third-party dependencies vetted and pinned?
- Is the build pipeline secured and auditable?
- Are firmware/software updates signed and verified?
- Is there a software bill of materials (SBOM)?
- Can you verify the provenance of hardware components?
- Are container images scanned and from trusted registries?

---

### L — Lifecycle Persistence
**Security Property Violated:** Recoverability / Clean State Assurance
**Definition:** An attacker establishes persistence that survives reboots, updates, factory resets, or other lifecycle transitions.

**Applicability:** Firmware, OS, thick clients, IoT. Less relevant for stateless thin clients and purely cloud-native SaaS (though container persistence and cloud account persistence apply).

**Common Threat Patterns:**
- Bootkit/rootkit surviving OS reinstallation
- Firmware-level implant persisting across updates
- Secure boot bypass allowing unsigned code at boot
- Rollback attacks (forcing downgrade to vulnerable firmware version)
- Persistence in management engine (Intel ME, AMD PSP)
- Hidden partitions or reserved storage areas
- UEFI implants
- Cloud account persistence (compromised IAM role, dormant access key)

**Key Questions to Ask:**
- Can the system be restored to a known-good state?
- Is the boot chain verified end-to-end (secure boot)?
- Are firmware updates authenticated and rollback-protected?
- What survives a factory reset? What doesn't?
- Are there hidden or undocumented storage areas?
- Can old credentials/sessions persist across password changes?

---

### V — Reverse Engineering / IP Violation
**Security Property Violated:** Intellectual Property Protection / Opacity
**Definition:** Extracting proprietary algorithms, protocols, keys, or business logic through analysis of the system.

**Applicability:** Thick clients, firmware, embedded systems, mobile apps, any distributed binary. Less relevant for server-side SaaS (but API behavior analysis still applies).

**Common Threat Patterns:**
- Binary decompilation and disassembly
- Protocol reverse engineering through traffic analysis
- Firmware extraction and analysis (dump via JTAG/SPI)
- Memory dumping to extract keys or proprietary data
- API behavior analysis to reconstruct business logic
- Model extraction attacks (ML model stealing via query access)
- Cloning/counterfeiting based on extracted designs
- String analysis revealing internal architecture

**Key Questions to Ask:**
- Is the distributed binary obfuscated or protected?
- Are proprietary algorithms implemented server-side where possible?
- Are cryptographic keys extractable from the binary/firmware?
- Is anti-tamper technology employed?
- Would reverse engineering of the protocol enable attacks?

---

## Security Properties Mapping {#security-properties}

| Category | Security Property | Core Question |
|----------|------------------|---------------|
| Spoofing | Authenticity | "Can I prove who you are?" |
| Tampering | Integrity | "Can I detect if something was changed?" |
| Repudiation | Non-repudiation | "Can I prove who did what?" |
| Info Disclosure | Confidentiality | "Can unauthorized parties see this data?" |
| Denial of Service | Availability | "Can I keep the system running?" |
| Elevation of Privilege | Authorization | "Are you allowed to do that?" |
| Physical Compromise | Tamper Resistance | "Can I trust the hardware hasn't been touched?" |
| Supply Chain | Provenance | "Can I trust where this component came from?" |
| Lifecycle Persistence | Recoverability | "Can I get back to a clean state?" |
| Rev Eng / IP Violation | Opacity | "Can my proprietary logic be extracted?" |
