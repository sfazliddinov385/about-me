<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Sarvarbek Fazliddinov. Security operations and detection engineering. M.S. Cybersecurity student at Georgia Tech. Timeline of one test run from my identity lab on 17 September 2026: 5 failed logons at 08:12:13, alert sent to Shuffle as a dry run at 08:12:19, live request held for approval at 08:25:05, approved at 08:26:06, 5 accounts disabled and confirmed in Active Directory at 08:28:01. An inset magnifies the last 160 milliseconds: the five accounts were disabled within 120 ms, then the Active Directory check ran.">
</picture>

I work on the defensive side of security. I write detections, test them against attack activity, and run the response. I'm in the M.S. Cybersecurity program at Georgia Tech on the Information Security track, and I finished a B.S. in Computer Science at Southern New Hampshire University in 2026.

The timeline above is a real test run from one of my labs, described under [Identity attack detection and response](#identity-attack-detection-and-response).

## Projects

### [AWS credential misuse lab](https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab)

Finds an attacker using stolen AWS keys by looking at what the account does. Speed alone fails: a rate limit catches fast attacks and almost nothing slow, and it fires on normal automation all day.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-aws-dark.svg">
  <img src="assets/fig-aws-light.svg" width="100%" alt="Line chart with 95 percent interval bands: CredWatch catches 78 to 93 percent of planted attacks at every speed, from 0.1 seconds to 1 hour between attacker actions. A rate limit catches 97 to 98 percent at 2 seconds or faster and 0 to 13 percent at 5 seconds or slower. Bar chart: false alarms per day are 85.2 for the rate limit and 0.7 for CredWatch.">
</picture>

These numbers come from synthetic data: planted attacks on 10 cloud accounts that were never used for tuning, about 60 attacks per point. The rate limit is shown at its best setting. The repo lists what the rules still miss. Built with CloudTrail, Splunk SPL, SQL, OPA, and Python.

### [Defender detection engineering lab](https://github.com/sfazliddinov385/defender-detection-engineering-lab)

I ran a six-stage attack against two Windows 11 hosts in Microsoft Defender for Endpoint. Defender logged every stage and raised no incident. I wrote four KQL rules, which produced three incidents, then worked the response through isolation and cleanup.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-defender-dark.svg">
  <img src="assets/fig-defender-light.svg" width="100%" alt="Six attack stages in order: brute force, encoded PowerShell, Run key persistence, discovery, RDP lateral movement, command and control. Defender logged all six and its built-in detections raised an incident for none. My KQL rules cover four: encoded PowerShell, Run key persistence, RDP lateral movement, and command and control. Defender merged the encoded PowerShell and Run key alerts into one multi-stage incident. Incidents raised: 0 before my rules, 3 after.">
</picture>

Built with Defender for Endpoint, KQL, Live Response, and the NIST 800-61 process.

### [Identity attack detection and response](https://github.com/sfazliddinov385/automated-identity-attack-detection-response)

Splunk detects password spraying against Active Directory and sends the alert to Shuffle. A PowerShell responder disables the accounts only after an admin approves, then checks Active Directory to confirm the change. The timeline at the top of this page is this lab's test run, and the five disabled accounts match five audit events in Splunk.

Built with Splunk, Shuffle, Active Directory, PowerShell, and Python.

### More projects

- [TokenGraph](https://github.com/sfazliddinov385/TokenGraph) investigates Microsoft 365 account takeover with four Sentinel rules. I tested credential removal in a live Entra tenant.
- [GridScope](https://github.com/sfazliddinov385/GridScope) checks sensor coverage on a power-grid network and flags unusual DNP3 and Modbus commands. It alerted on 4 of 4 abnormal recordings and 0 of 3 normal ones.
- [DriftGuard](https://github.com/sfazliddinov385/DriftGuard) replays Sigma rules against recorded Windows logs, so a broken rule fails before it ships. It found 10 of 10 expected records and flagged 0 of 91 normal process starts.

Earlier work: an [AI triage agent for Microsoft Sentinel](https://github.com/sfazliddinov385/ai-sentinel-triage-agent) and [network traffic investigations](https://github.com/sfazliddinov385/threat-investigations) in Wireshark.

### Tests on main

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-tests-dark.svg">
  <img src="assets/fig-tests-light.svg" width="100%" alt="Latest finished test run on the main branch of four projects: AWS credential misuse lab, TokenGraph, GridScope, and DriftGuard, each with its result and date.">
</picture>

A [scheduled job](.github/workflows/figures.yml) reads these results from GitHub Actions and redraws the table. The runs themselves are public: [AWS lab](https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab/actions/workflows/ci.yml), [TokenGraph](https://github.com/sfazliddinov385/TokenGraph/actions/workflows/ci.yml), [GridScope](https://github.com/sfazliddinov385/GridScope/actions/workflows/gridscope-ci.yml), [DriftGuard](https://github.com/sfazliddinov385/DriftGuard/actions/workflows/replay-validation.yml).

## Experience

**Incoming Cybersecurity Intern, MISO Cyber Threat Action Center.** Summer 2027, Carmel, Indiana.

**Software Engineer Intern, Walmart Global Tech.** I shipped production features on an enterprise application used by more than 200 people. My work cut page load time by 18%, raised adoption by 25%, and automated a manual report from 4 hours down to 30 minutes, worth roughly $120K a year.

**IT Intern, Ignite Professional Studies.** Front-line technical support: fixing hardware and software issues, setting up end-user devices, and keeping day-to-day IT running.

## Certifications

| Earned | In progress | Planned |
|---|---|---|
| CompTIA Security+ | CompTIA CySA+ | Microsoft SC-200 |
| CompTIA A+ | | BTL1 |
| AWS Cloud Practitioner | | Splunk Core Certified User |

## Tools

**Security operations:** Splunk, Microsoft Sentinel, Defender for Endpoint, Shuffle, Sigma, Wireshark, Nmap, MITRE ATT&CK

**Languages:** Python, KQL, SPL, SQL, PowerShell, Bash, JavaScript, C++

**Platforms:** AWS, Azure, Entra ID, Active Directory, Windows Server, Linux, Kali, Docker

## How this page is built

The figures are drawn by [`tools/build.py`](tools/build.py) from the files in [`data/`](data). The same job refreshes the AWS lab numbers and the test table from the project repos each day, and commits only when something changed. The timeline and the Defender chart come from fixed records of those two lab runs.

## Contact

[LinkedIn](https://www.linkedin.com/in/sarvarbekfazliddinov/) or [sfazliddinov385@gmail.com](mailto:sfazliddinov385@gmail.com). I'm based in Bentonville, Arkansas, and open to remote work and relocation.
