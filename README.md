<div align="center">

<a href="https://github.com/sfazliddinov385">
  <img src="assets/banner.svg" width="100%" alt="Sarvarbek Fazliddinov. Blue team security operations: detection engineering, SIEM, incident response. M.S. Cybersecurity at Georgia Tech." />
</a>

<br/><br/>

[![about](https://img.shields.io/badge/-01_about-00b4d8?style=for-the-badge&labelColor=0a0e27)](#-01--about)
[![projects](https://img.shields.io/badge/-02_projects-00b4d8?style=for-the-badge&labelColor=0a0e27)](#-02--projects)
[![certs](https://img.shields.io/badge/-03_certs-00b4d8?style=for-the-badge&labelColor=0a0e27)](#-03--certifications)
[![stack](https://img.shields.io/badge/-04_stack-00b4d8?style=for-the-badge&labelColor=0a0e27)](#-04--stack)
[![contact](https://img.shields.io/badge/-05_contact-00b4d8?style=for-the-badge&labelColor=0a0e27)](#-05--contact)

</div>

```yaml
name:        Sarvarbek Fazliddinov (Bek)
location:    Bentonville, AR
current:     Information Security Graduate Student @ Georgia Tech | Walmart
completed:   B.S. Computer Science @ SNHU          [May 2026]
graduate:    M.S. Cybersecurity @ Georgia Tech
track:       Information Security
focus:       detection engineering · SIEM · incident response · threat hunting
```

---

## `▸ 01 ·` ABOUT

I'm a graduate student in the **M.S. Cybersecurity program at Georgia Tech**, studying on the **Information Security track**. I recently completed my **B.S. in Computer Science at Southern New Hampshire University**, where I concentrated in Data Analytics.

My focus is blue team security operations: detection engineering, SIEM tuning, incident response, and threat hunting. I build labs, write detection rules, test them against attack activity, and write down what worked and what did not.

Previously, I interned as a **Software Engineer at Walmart Global Tech**, where I shipped production features on an enterprise application used by **200+ people**. My work cut page load time by **18%**, drove a **25% increase in adoption**, and automated a manual reporting process from **4 hours down to 30 minutes**, an **87% time reduction** worth roughly **$120K in annual savings**.

I also worked as an **IT Intern at Ignite Professional Studies**, providing front-line technical support: troubleshooting and resolving hardware and software issues, setting up and configuring end-user devices, and keeping day-to-day IT operations running.

---

## `▸ 02 ·` PROJECTS

Each card opens the repo. Every number comes from that repo's own test results.

<p align="center">
  <a href="https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab"><img src="assets/card-credwatch.svg" width="49%" alt="AWS Credential Misuse Lab. Tells an attacker using stolen AWS keys apart from normal automation. 86% of planted attacks caught at 0.7 false alarms a day, on synthetic data. CloudTrail, Splunk SPL, SQL, OPA, Python." /></a>
  <a href="https://github.com/sfazliddinov385/defender-detection-engineering-lab"><img src="assets/card-defender.svg" width="49%" alt="Defender Detection Engineering Lab. Six-stage attack against Defender for Endpoint. 0 incidents by default, 3 after four custom KQL rules, one of them multi-stage. MDE, KQL, Live Response, NIST 800-61." /></a>
</p>
<p align="center">
  <a href="https://github.com/sfazliddinov385/automated-identity-attack-detection-response"><img src="assets/card-identity.svg" width="49%" alt="Identity Attack Detection and Response. Detects password spraying in Splunk, sends it to Shuffle, and disables accounts only after approval. 5 of 5 accounts verified disabled and matched to 4725 audit events. Splunk, Shuffle SOAR, Active Directory, PowerShell." /></a>
  <a href="https://github.com/sfazliddinov385/TokenGraph"><img src="assets/card-tokengraph.svg" width="49%" alt="TokenGraph. Investigates a possible Microsoft 365 account takeover. 4 Sentinel rules, plus a live Entra credential removal test. Sentinel, KQL, Entra ID, Python." /></a>
</p>
<p align="center">
  <a href="https://github.com/sfazliddinov385/GridScope"><img src="assets/card-gridscope.svg" width="49%" alt="GridScope. Checks which power-grid network connections a sensor can see and flags unusual DNP3 and Modbus commands. 4 of 4 abnormal recordings alerted, 0 alerts on normal traffic. DNP3, Modbus, TShark, NERC CIP-015." /></a>
  <a href="https://github.com/sfazliddinov385/DriftGuard"><img src="assets/card-driftguard.svg" width="49%" alt="DriftGuard. Replays Sigma rules against recorded Windows logs to catch rules that pass a syntax check but miss the event. 10 of 10 expected records found, 0 of 91 normal process starts flagged. Sigma, Splunk, GitHub Actions, pytest." /></a>
</p>

| Project | Area | What it shows |
|---|---|---|
| [AWS Credential Misuse Lab](https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab) | Cloud detection | Behavior-based detection measured against a rate-limit baseline, with a Splunk and SQL version of every rule |
| [Defender Detection Engineering Lab](https://github.com/sfazliddinov385/defender-detection-engineering-lab) | Endpoint | Custom KQL detections, incident correlation, and a full NIST 800-61 response |
| [Identity Attack Detection and Response](https://github.com/sfazliddinov385/automated-identity-attack-detection-response) | Identity and SOAR | Password spray detection with an approval step before any account is disabled |
| [TokenGraph](https://github.com/sfazliddinov385/TokenGraph) | Microsoft 365 | Account takeover investigation across sign-ins, mailbox changes, and credentials |
| [GridScope](https://github.com/sfazliddinov385/GridScope) | OT and power grid | Sensor coverage and industrial protocol monitoring mapped to NERC CIP-015 |
| [DriftGuard](https://github.com/sfazliddinov385/DriftGuard) | Detection as code | Sigma rule testing by log replay, with CI that blocks a broken rule |

More work: [AI Sentinel Triage Agent](https://github.com/sfazliddinov385/ai-sentinel-triage-agent) · [Network Traffic Investigations](https://github.com/sfazliddinov385/threat-investigations)

---

## `▸ 03 ·` CERTIFICATIONS

<div align="center">

| &nbsp;&nbsp;EARNED&nbsp;&nbsp; | &nbsp;&nbsp;IN PROGRESS&nbsp;&nbsp; | &nbsp;&nbsp;QUEUED&nbsp;&nbsp; |
|:---:|:---:|:---:|
| ✅ CompTIA A+ | 🟡 CompTIA CySA+ | ⬜ BTL1 |
| ✅ CompTIA Security+ | | ⬜ Splunk Core Certified User |
| ✅ AWS Cloud Practitioner | | ⬜ Microsoft SC-200 |

</div>

---

## `▸ 04 ·` STACK

<p align="center">
  <img src="assets/stack.svg" width="100%" alt="Security operations: Splunk, Microsoft Sentinel, Defender for Endpoint, Shuffle SOAR, Sigma, Wireshark, Nmap, MITRE ATT&CK. Languages: Python, KQL, SPL, SQL, PowerShell, Bash, JavaScript, C++. Platforms: AWS, Azure, Entra ID, Active Directory, Windows Server, Linux, Kali, Docker." />
</p>

---

## `▸ 05 ·` CONTACT

<div align="center">

<a href="https://www.linkedin.com/in/sarvarbekfazliddinov/">
  <img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" />
</a>
<a href="mailto:sfazliddinov385@gmail.com">
  <img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
</a>
<a href="https://github.com/sfazliddinov385">
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" />
</a>

<br/><br/>

Based in **Bentonville, Arkansas**. Open to remote + relocation.

</div>
