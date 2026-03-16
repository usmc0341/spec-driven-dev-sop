---
title: Compliance Assessment
owner: "[CUSTOMIZE] Engineering Lead / Legal / Compliance Officer"
author: "[CUSTOMIZE] Your Name"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Determine which regulatory and compliance frameworks apply to the system before
  design begins. This assessment must be completed and reviewed by legal counsel
  before the Software Requirements Specification (SRS) is finalized. Every question
  in this document must be answered. "We don't know" is a blocker -- it means the
  question must be researched and answered before proceeding.
---

# Compliance Assessment

> **When to complete:** Before the SRS is written. Compliance requirements shape
> architecture (data residency, encryption, audit logging, retention), user-facing
> features (consent management, data export, erasure), and operational processes
> (incident notification, audit). Discovering compliance requirements after design
> is complete forces expensive rework.
>
> **Blocking rule:** Every question in this document must have an answer. "We don't
> know" is not an answer -- it is a blocker. If you do not know the answer, stop
> and research it before proceeding. Do not guess. Do not assume. Engage legal
> counsel.

---

## 1. Geographic Scope

Understanding where the system operates, where its users are, and where data is
stored determines which regulations apply.

### 1.1 Operating Countries

| Question | Answer |
|---|---|
| **In which countries will the system be available to users?** | `[CUSTOMIZE]` (List all countries. "Worldwide" is not acceptable -- list the specific countries or regions you are targeting at launch.) |
| **In which countries will the system be marketed?** | `[CUSTOMIZE]` (Marketing to a country may trigger regulatory obligations even if you have no entity there.) |
| **In which countries does the organization have a legal entity?** | `[CUSTOMIZE]` |
| **Are there countries where the system will be explicitly blocked/unavailable?** | `[CUSTOMIZE]` (Sanctions compliance: OFAC, EU sanctions lists.) |

### 1.2 Data Storage and Processing

| Question | Answer |
|---|---|
| **Where will data be stored at rest?** | `[CUSTOMIZE]` (Country and region. Cloud provider region names are acceptable, e.g., "AWS us-east-1, US".) |
| **Where will data be processed?** | `[CUSTOMIZE]` (May differ from storage if using CDNs, edge computing, or multi-region architectures.) |
| **Will data cross international borders?** | `[CUSTOMIZE]` (If yes, list the origin and destination countries for each data flow.) |
| **Are there data residency requirements?** | `[CUSTOMIZE]` (Some countries require that certain data types remain within their borders. Russia, China, Indonesia, India, and several EU member states have data localization laws.) |
| **What transfer mechanisms are in place for cross-border data?** | `[CUSTOMIZE]` (Standard Contractual Clauses, adequacy decisions, Binding Corporate Rules, consent, etc.) |

---

## 2. Data Type Assessment

The type of data the system processes determines which regulations apply. Answer
every row. If a data type is not processed, mark it "No" and explain briefly.

### 2.1 Data Classification Matrix

| Data Type | Processed? | Stored? | Volume Estimate | Applicable Regulation |
|---|---|---|---|---|
| **EU/UK personal data** (any data relating to an identified or identifiable natural person who is an EU/UK resident) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | GDPR (EU) / UK GDPR |
| **California resident personal information** (real name, alias, postal address, unique personal identifier, online identifier, IP address, email, social security number, etc.) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | CCPA / CPRA |
| **Protected Health Information (PHI)** (individually identifiable health information created or received by a covered entity or business associate) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | HIPAA |
| **Payment card data** (primary account number, cardholder name, expiration date, service code, full track data, CVV) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | PCI DSS |
| **Financial data** (bank account numbers, investment information, credit reports, income data) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | SOX, GLBA, consult legal |
| **Children's data** (data knowingly collected from children under 13 in the US, under 16 in the EU) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | COPPA (US), GDPR Art. 8 (EU) |
| **Biometric data** (fingerprints, facial recognition, voice prints, retinal scans) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | BIPA (Illinois), GDPR Art. 9, state-specific laws |
| **Government data** (data processed on behalf of a government agency) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | FedRAMP, ITAR, state-specific requirements |
| **Employee/HR data** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | GDPR, local labor laws, consult legal |
| **Geolocation data** (precise location data) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | GDPR, CCPA, state-specific (e.g., CPRA sensitive PI) |

### 2.2 Regulatory Decision Tree

Use this decision tree to determine which per-regulation blocks (Section 3) must
be completed.

```
Is the system available to EU/UK residents?
├── Yes → Complete GDPR block (Section 3.1)
└── No → Skip GDPR block

Does the system process California residents' personal information?
├── Yes, and annual gross revenue > $25M OR process data of 100k+ consumers/households OR derive 50%+ revenue from selling PI
│   └── Complete CCPA/CPRA block (Section 3.2)
└── No → Skip CCPA/CPRA block

Does the system process Protected Health Information?
├── Yes → Complete HIPAA block (Section 3.3)
└── No → Skip HIPAA block

Does the system process, store, or transmit payment card data?
├── Yes → Complete PCI DSS block (Section 3.4)
└── No → Skip PCI DSS block

Does the system process financial data subject to SOX, GLBA, or other financial regulations?
├── Yes → Consult legal. Complete a custom regulation block.
└── No → Skip financial block

Does the system process government data or serve government agencies?
├── Yes → Complete FedRAMP block (or applicable government standard)
└── No → Skip government block
```

---

## 3. Per-Regulation Compliance Blocks

Complete one block for each regulation identified in the Data Type Assessment.

---

### 3.1 GDPR (General Data Protection Regulation)

| Field | Value |
|---|---|
| **Regulation** | Regulation (EU) 2016/679 (GDPR) |
| **Version / Effective Date** | May 25, 2018 (current) |
| **Supervisory Authority** | `[CUSTOMIZE]` (Lead supervisory authority based on main establishment. E.g., CNIL for France, ICO for UK.) |
| **Data Protection Officer (DPO)** | `[CUSTOMIZE]` Required / Not required / Appointed: [name] |

#### Key Obligations

| Obligation | How We Comply | Status |
|---|---|---|
| **Lawful basis for processing** (Art. 6) | `[CUSTOMIZE]` (Consent, contract, legitimate interest, legal obligation, vital interests, public task. Document the lawful basis for each processing activity.) | `[CUSTOMIZE]` |
| **Data minimization** (Art. 5(1)(c)) | `[CUSTOMIZE]` (Only process data that is adequate, relevant, and limited to what is necessary.) | `[CUSTOMIZE]` |
| **Purpose limitation** (Art. 5(1)(b)) | `[CUSTOMIZE]` (Data collected for specified, explicit, and legitimate purposes.) | `[CUSTOMIZE]` |
| **Storage limitation** (Art. 5(1)(e)) | `[CUSTOMIZE]` (Define retention periods for each data category. Data not kept longer than necessary.) | `[CUSTOMIZE]` |
| **Integrity and confidentiality** (Art. 5(1)(f)) | `[CUSTOMIZE]` (Encryption at rest and in transit, access controls, audit logging.) | `[CUSTOMIZE]` |

#### Technical Controls

| Control | Implementation | Status |
|---|---|---|
| **Encryption at rest** | `[CUSTOMIZE]` (AES-256, cloud KMS, customer-managed keys) | `[CUSTOMIZE]` |
| **Encryption in transit** | `[CUSTOMIZE]` (TLS 1.2+, certificate pinning) | `[CUSTOMIZE]` |
| **Access controls** | `[CUSTOMIZE]` (RBAC, principle of least privilege, MFA) | `[CUSTOMIZE]` |
| **Audit logging** | `[CUSTOMIZE]` (All access to personal data is logged with who, when, what) | `[CUSTOMIZE]` |
| **Pseudonymization / anonymization** | `[CUSTOMIZE]` (Where applicable, personal data is pseudonymized in storage) | `[CUSTOMIZE]` |
| **Data Protection Impact Assessment (DPIA)** | `[CUSTOMIZE]` (Required for high-risk processing. Document the DPIA.) | `[CUSTOMIZE]` |

#### Data Subject Rights

| Right | Implementation | Response SLA |
|---|---|---|
| **Right of access** (Art. 15) | `[CUSTOMIZE]` (Mechanism for users to request all data held about them.) | 30 days |
| **Right to rectification** (Art. 16) | `[CUSTOMIZE]` (Mechanism for users to correct inaccurate data.) | 30 days |
| **Right to erasure** (Art. 17) | `[CUSTOMIZE]` (Mechanism for users to request deletion of their data. Define what is deleted vs. anonymized vs. retained for legal obligation.) | 30 days |
| **Right to data portability** (Art. 20) | `[CUSTOMIZE]` (Mechanism to export data in a structured, machine-readable format.) | 30 days |
| **Right to restrict processing** (Art. 18) | `[CUSTOMIZE]` | 30 days |
| **Right to object** (Art. 21) | `[CUSTOMIZE]` | 30 days |

#### Incident Notification

| Requirement | Value |
|---|---|
| **Notification to supervisory authority** | Within 72 hours of becoming aware of a personal data breach (Art. 33). |
| **Notification to data subjects** | Without undue delay when the breach is likely to result in a high risk to the rights and freedoms of individuals (Art. 34). |
| **Internal escalation process** | `[CUSTOMIZE]` (Who is notified internally? What is the chain of command?) |

#### Third-Party Processors

| Processor | Purpose | DPA Executed | Sub-Processors |
|---|---|---|---|
| `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

#### Audit Requirements

| Audit | Frequency |
|---|---|
| Records of Processing Activities (Art. 30) update | Annually or on material change |
| DPIA review | Annually or on material change |
| Processor DPA review | Annually |
| Data retention compliance check | Quarterly |

---

### 3.2 CCPA / CPRA (California Consumer Privacy Act / California Privacy Rights Act)

| Field | Value |
|---|---|
| **Regulation** | CCPA (Cal. Civ. Code 1798.100-199.100) as amended by CPRA |
| **Effective Date** | January 1, 2023 (CPRA amendments) |
| **Applicability confirmed** | `[CUSTOMIZE]` Yes / No / Pending legal review |

#### Key Obligations

| Obligation | How We Comply | Status |
|---|---|---|
| **Right to know** | `[CUSTOMIZE]` (Disclose categories and specific pieces of personal information collected, sources, purposes, and third parties shared with.) | `[CUSTOMIZE]` |
| **Right to delete** | `[CUSTOMIZE]` (Delete personal information upon request, with defined exceptions.) | `[CUSTOMIZE]` |
| **Right to opt-out of sale/sharing** | `[CUSTOMIZE]` ("Do Not Sell or Share My Personal Information" link. Define whether any data sharing constitutes a "sale.") | `[CUSTOMIZE]` |
| **Right to correct** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Right to limit use of sensitive PI** | `[CUSTOMIZE]` (CPRA addition. Limit use of sensitive personal information to specified purposes.) | `[CUSTOMIZE]` |
| **Privacy policy** | `[CUSTOMIZE]` (Updated annually. Includes all required disclosures.) | `[CUSTOMIZE]` |

#### Technical Controls

| Control | Implementation | Status |
|---|---|---|
| **Data inventory** | `[CUSTOMIZE]` (Maintain an inventory of all personal information collected, categories, purposes, and retention.) | `[CUSTOMIZE]` |
| **Opt-out mechanism** | `[CUSTOMIZE]` (Technical implementation of the opt-out signal, including Global Privacy Control (GPC) support.) | `[CUSTOMIZE]` |
| **Consent management** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Data deletion pipeline** | `[CUSTOMIZE]` (Automated pipeline to delete data from all systems, backups, and third parties within 45 days of a valid request.) | `[CUSTOMIZE]` |

---

### 3.3 HIPAA (Health Insurance Portability and Accountability Act)

| Field | Value |
|---|---|
| **Regulation** | HIPAA (45 CFR Parts 160, 162, 164) |
| **Role** | `[CUSTOMIZE]` Covered Entity / Business Associate / Neither |
| **BAA required** | `[CUSTOMIZE]` Yes / No |
| **BAA executed** | `[CUSTOMIZE]` Yes / No / Pending |

#### Key Obligations

| Obligation | How We Comply | Status |
|---|---|---|
| **Privacy Rule** | `[CUSTOMIZE]` (Minimum necessary standard, permitted uses and disclosures, patient authorization.) | `[CUSTOMIZE]` |
| **Security Rule** | `[CUSTOMIZE]` (Administrative, physical, and technical safeguards.) | `[CUSTOMIZE]` |
| **Breach Notification Rule** | `[CUSTOMIZE]` (Notification to individuals within 60 days, to HHS, and to media if >500 individuals affected.) | `[CUSTOMIZE]` |

#### Technical Safeguards

| Safeguard | Implementation | Status |
|---|---|---|
| **Access control** | `[CUSTOMIZE]` (Unique user identification, emergency access procedure, automatic logoff, encryption/decryption.) | `[CUSTOMIZE]` |
| **Audit controls** | `[CUSTOMIZE]` (Hardware, software, and procedural mechanisms to record and examine access to ePHI.) | `[CUSTOMIZE]` |
| **Integrity controls** | `[CUSTOMIZE]` (Mechanisms to authenticate ePHI. Hash or digital signature for data at rest.) | `[CUSTOMIZE]` |
| **Transmission security** | `[CUSTOMIZE]` (Encryption of ePHI in transit. TLS 1.2+ minimum.) | `[CUSTOMIZE]` |

---

### 3.4 PCI DSS (Payment Card Industry Data Security Standard)

| Field | Value |
|---|---|
| **Standard** | PCI DSS v4.0 |
| **SAQ Level** | `[CUSTOMIZE]` (SAQ A, A-EP, D, or full ROC depending on processing volume and method.) |
| **Cardholder Data Environment (CDE) defined** | `[CUSTOMIZE]` Yes / No |

#### Key Requirements

| PCI DSS Requirement | How We Comply | Status |
|---|---|---|
| **Req 1: Network security controls** | `[CUSTOMIZE]` (Firewall, segmentation, no public access to CDE.) | `[CUSTOMIZE]` |
| **Req 2: Secure configurations** | `[CUSTOMIZE]` (No vendor defaults, hardened configurations.) | `[CUSTOMIZE]` |
| **Req 3: Protect stored account data** | `[CUSTOMIZE]` (Encryption, tokenization, masking. Minimize storage. Never store CVV.) | `[CUSTOMIZE]` |
| **Req 4: Encrypt transmission** | `[CUSTOMIZE]` (TLS 1.2+ for all cardholder data in transit.) | `[CUSTOMIZE]` |
| **Req 5: Malware protection** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Req 6: Secure development** | `[CUSTOMIZE]` (Secure SDLC, code review, vulnerability management.) | `[CUSTOMIZE]` |
| **Req 7: Restrict access** | `[CUSTOMIZE]` (Need-to-know, least privilege.) | `[CUSTOMIZE]` |
| **Req 8: Identify users** | `[CUSTOMIZE]` (Unique IDs, MFA for CDE access.) | `[CUSTOMIZE]` |
| **Req 9: Physical access** | `[CUSTOMIZE]` (Cloud: covered by cloud provider's attestation.) | `[CUSTOMIZE]` |
| **Req 10: Log and monitor** | `[CUSTOMIZE]` (Audit trails, log review, tamper-evident logging.) | `[CUSTOMIZE]` |
| **Req 11: Test security** | `[CUSTOMIZE]` (Vulnerability scans, penetration tests, IDS/IPS.) | `[CUSTOMIZE]` |
| **Req 12: Security policy** | `[CUSTOMIZE]` (Information security policy, risk assessment, incident response.) | `[CUSTOMIZE]` |

#### Certification

| Certification | Status | Expiry |
|---|---|---|
| **SAQ / ROC** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **ASV scan** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Penetration test** | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

---

## 4. Implementation Checklist

After completing the per-regulation blocks above, confirm that every identified
requirement has a corresponding implementation plan.

### 4.1 Cross-Cutting Technical Controls

These controls support multiple regulations. Implement once, document per regulation.

| Control | Supports | Implementation | Owner | Status |
|---|---|---|---|---|
| **Encryption at rest** | GDPR, HIPAA, PCI DSS | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Encryption in transit** | GDPR, HIPAA, PCI DSS | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Access control (RBAC)** | GDPR, HIPAA, PCI DSS | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Audit logging** | GDPR, HIPAA, PCI DSS, SOX | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Data retention and deletion** | GDPR, CCPA/CPRA, HIPAA | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Incident response and breach notification** | GDPR, HIPAA, PCI DSS | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Consent management** | GDPR, CCPA/CPRA | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Data subject rights fulfillment** | GDPR, CCPA/CPRA | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |
| **Vulnerability management** | PCI DSS, HIPAA, general security | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

### 4.2 Gaps and Action Items

| Gap | Regulation | Priority | Owner | Due Date | Status |
|---|---|---|---|---|---|
| `[CUSTOMIZE]` | `[CUSTOMIZE]` | Critical / High / Medium | `[CUSTOMIZE]` | `[CUSTOMIZE]` | `[CUSTOMIZE]` |

---

## 5. Review Cadence

<!-- [CUSTOMIZE] Adjust the review frequency based on your regulatory environment. Organizations in heavily regulated industries (healthcare, finance) may need more frequent reviews. -->

| Review | Frequency | Trigger |
|---|---|---|
| **Full compliance assessment** | Annually | Calendar-based. Also triggered by material change (new country, new data type, new regulation, acquisition, new vendor processing personal data). |
| **Regulation-specific audit** | Per regulation (see per-regulation blocks above) | As defined in each regulation block. |
| **Data inventory update** | Quarterly | Calendar-based. Also triggered by new data collection, new processing activity, or new third-party processor. |
| **Privacy policy review** | Annually (CCPA/CPRA requires annual update) | Calendar-based. |
| **DPA / BAA review** | Annually | Calendar-based. Also triggered by vendor change. |
| **Incident response plan test** | Annually | Calendar-based. Also triggered by significant organizational change. |
| **Legal counsel review** | At each full assessment | Calendar-based. Legal reviews every full assessment. |

---

## 6. Sign-Off

This compliance assessment must be reviewed and signed off by the following roles
before the SRS is finalized.

| Role | Name | Date | Signature |
|---|---|---|---|
| **Engineering Lead** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| **Legal Counsel** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| **Compliance Officer** (if applicable) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| **Data Protection Officer** (if applicable) | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
| **Product Manager** | `[CUSTOMIZE]` | `[CUSTOMIZE]` | |
