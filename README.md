[![Sarvarbek Fazliddinov’s Windows 7 desktop with Command Prompt. Open the interactive portfolio.](assets/desktop/banner-desktop.svg)](https://sfazliddinov385.github.io/)

I’m **Sarvarbek Fazliddinov**. I study cybersecurity at Georgia Tech and I’m joining MISO’s Cyber Threat Action Center as a cybersecurity intern in summer 2027.

I write detection rules, test them against attack activity and build tools to help analysts respond.

[Open my Windows 7 desktop](https://sfazliddinov385.github.io/) · [Investigate a simulated alert](https://sfazliddinov385.github.io/#investigate) · [Read my résumé](https://sfazliddinov385.github.io/#resume)

<a id="projects"></a>
<picture>
<img src="assets/desktop/explorer.svg" width="100%" alt="Projects">
</picture>

Open a folder to see the lab results and source code.

<details>
<summary><picture><img src="assets/desktop/folder-aws.svg" width="36" align="middle" alt=""></picture> AWS credential misuse</summary>

A rate limit caught fast attacks but missed nearly all the slow ones. I tested whether changes in an AWS identity’s behavior could catch both. On synthetic data, CredWatch raised 0.7 false alarms per day compared with 85.2 for the rate limit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-aws-dark.svg">
  <img src="assets/fig-aws-light.svg" width="100%" alt="Line chart with 95 percent interval bands: CredWatch catches 78 to 93 percent of planted attacks at every speed, from 0.1 seconds to 1 hour between attacker actions. A rate limit catches 97 to 98 percent at 2 seconds or faster and 0 to 13 percent at 5 seconds or slower. Bar chart: false alarms per day are 85.2 for the rate limit and 0.7 for CredWatch.">
</picture>

I tested on 10 cloud accounts that I held out of tuning, with about 60 planted attacks at each speed. The chart shows the rate limit at its best setting. The case study covers a separate replay of a published intrusion and the two days my rule still missed.

CloudTrail, Splunk SPL, SQL, OPA and Python.

[View repository](https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab) · [Open the case study](https://sfazliddinov385.github.io/#case)

</details>

<details>
<summary><picture><img src="assets/desktop/folder-defender.svg" width="36" align="middle" alt=""></picture> Microsoft Defender detection engineering</summary>

I ran a six-stage attack against two Windows 11 hosts. Defender logged every stage without opening an incident. My four KQL rules produced three incidents. I then worked through isolation and cleanup.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-defender-dark.svg">
  <img src="assets/fig-defender-light.svg" width="100%" alt="Six attack stages in order: brute force, encoded PowerShell, Run key persistence, discovery, RDP lateral movement, command and control. Defender logged all six and its built-in detections raised an incident for none. My KQL rules cover four: encoded PowerShell, Run key persistence, RDP lateral movement, and command and control. Defender merged the encoded PowerShell and Run key alerts into one multi-stage incident. Incidents raised: 0 before my rules, 3 after.">
</picture>

Microsoft Defender for Endpoint, KQL, Live Response and NIST 800-61.

[View repository](https://github.com/sfazliddinov385/defender-detection-engineering-lab)

</details>

<details>
<summary><picture><img src="assets/desktop/folder-identity.svg" width="36" align="middle" alt=""></picture> Active Directory attack detection and response</summary>

Splunk detects password spraying and sends an alert to Shuffle. A PowerShell responder waits for an administrator’s approval, disables the test accounts, then checks Active Directory. I matched all five disabled accounts to Event ID 4725 in Splunk.

Splunk, Shuffle, Active Directory, PowerShell and Python.

[View repository](https://github.com/sfazliddinov385/automated-identity-attack-detection-response) · [Read the test record](https://github.com/sfazliddinov385/automated-identity-attack-detection-response/blob/main/docs/validation-2026-09-17.md)

</details>

<details>
<summary><picture><img src="assets/desktop/folder-m365.svg" width="36" align="middle" alt=""></picture> Microsoft 365 account takeover</summary>

I wrote four Microsoft Sentinel rules to connect sign-ins with mailbox changes, new credentials and activity after sign-out. I also tested credential removal in a live Entra tenant.

[View repository](https://github.com/sfazliddinov385/Microsoft-365-account-takeover-lab)

</details>

<details>
<summary><picture><img src="assets/desktop/folder-grid.svg" width="36" align="middle" alt=""></picture> Power grid network monitoring</summary>

I checked sensor coverage and flagged unusual DNP3 and Modbus commands. The rules alerted on all four abnormal recordings and none of the three normal recordings.

[View repository](https://github.com/sfazliddinov385/Power-grid-network-monitoring-lab) · [Open the live dashboard](https://sfazliddinov385.github.io/Power-grid-network-monitoring-lab/)

</details>

<details>
<summary><picture><img src="assets/desktop/folder-drift.svg" width="36" align="middle" alt=""></picture> DriftGuard</summary>

I replayed Sigma rules against recorded Windows logs to catch broken detections before deployment. The rules found all 10 expected records and flagged none of the 91 normal process starts.

[View repository](https://github.com/sfazliddinov385/DriftGuard) · [Open the dashboard](https://sfazliddinov385.github.io/DriftGuard/)

</details>

Earlier work includes an [AI triage agent for Microsoft Sentinel](https://github.com/sfazliddinov385/ai-sentinel-triage-agent) and [network traffic investigations in Wireshark](https://github.com/sfazliddinov385/threat-investigations).

## Identity attack detection and response

Five failed logons triggered a Splunk alert. The first run stopped at Shuffle. On the live run, an administrator had to approve the request before PowerShell could disable any accounts.

[![Event Viewer replay of my September 17, 2026 lab. Five failed logons at 08:12:13, a dry run at 08:12:19, approval requested at 08:25:05 and granted at 08:26:06. Active Directory confirmed five disabled accounts at 08:28:01.](assets/desktop/events.svg)](https://github.com/sfazliddinov385/automated-identity-attack-detection-response/blob/main/docs/validation-2026-09-17.md)

Only **120 milliseconds** separated the first and last account disable events. [See the test record](https://github.com/sfazliddinov385/automated-identity-attack-detection-response/blob/main/docs/validation-2026-09-17.md).

<details>
<summary>View the full timeline and the final 160 milliseconds</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Sarvarbek Fazliddinov. Security operations and detection engineering. M.S. Cybersecurity student at Georgia Tech. Timeline of one test run from my identity lab on 17 September 2026: 5 failed logons at 08:12:13, alert sent to Shuffle as a dry run at 08:12:19, live request held for approval at 08:25:05, approved at 08:26:06, 5 accounts disabled and confirmed in Active Directory at 08:28:01. An inset magnifies the last 160 milliseconds: the five accounts were disabled within 120 ms, then the Active Directory check ran.">
</picture>

</details>

## Tests on main

<picture>
<img src="assets/desktop/tests.svg" width="100%" alt="Latest GitHub Actions results and dates for the AWS, Microsoft 365, power grid and DriftGuard labs. Links to all four run histories follow.">
</picture>

A [daily job](.github/workflows/figures.yml) checks the latest 20 completed runs for each project. Tall green bars show passes, short red bars show failures, and amber bars show other outcomes.

[AWS lab](https://github.com/sfazliddinov385/aws-credential-misuse-detection-lab/actions/workflows/ci.yml) · [Microsoft 365](https://github.com/sfazliddinov385/Microsoft-365-account-takeover-lab/actions/workflows/ci.yml) · [Power grid](https://github.com/sfazliddinov385/Power-grid-network-monitoring-lab/actions/workflows/gridscope-ci.yml) · [DriftGuard](https://github.com/sfazliddinov385/DriftGuard/actions/workflows/replay-validation.yml)

<details>
<summary>See what each workflow tests</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fig-tests-dark.svg">
  <img src="assets/fig-tests-light.svg" width="100%" alt="Latest finished test run on the main branch of four projects: AWS credential misuse lab, Microsoft 365 account takeover lab, Power grid network monitoring lab, and DriftGuard, each with its result and date.">
</picture>

</details>

## Experience

**Incoming Cybersecurity Intern, MISO Cyber Threat Action Center.** Summer 2027, Carmel, Indiana.

**Software Engineer Intern, Walmart Global Tech.** I shipped production features on an enterprise application used by more than 200 people. My work cut page load time by 18%, raised adoption by 25%, and automated a manual report from 4 hours down to 30 minutes, worth roughly $120K a year.

**IT Intern, Ignite Professional Studies.** Front-line technical support: fixing hardware and software issues, setting up end-user devices, and keeping day-to-day IT running.

## Education

I’m pursuing an M.S. in Cybersecurity at Georgia Tech on the Information Security track. I earned my B.S. in Computer Science from Southern New Hampshire University in 2026.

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

## Contact

I’m based in Bentonville, Arkansas. You can reach me at [sfazliddinov385@gmail.com](mailto:sfazliddinov385@gmail.com).

<a href="https://sfazliddinov385.github.io/"><img src="assets/desktop/task-orb.svg" width="25%" alt="Portfolio"></a><a href="https://sfazliddinov385.github.io/#resume"><img src="assets/desktop/task-resume.svg" width="25%" alt="Résumé"></a><a href="https://www.linkedin.com/in/sarvarbekfazliddinov/"><img src="assets/desktop/task-card.svg" width="25%" alt="LinkedIn"></a><a href="mailto:sfazliddinov385@gmail.com"><img src="assets/desktop/task-mail.svg" width="25%" alt="Email"></a>
