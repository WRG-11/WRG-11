# WinstonRedGuard (WRG-11)

<pre>
<b>WW      WW  RRRRRR      GGGGGG</b>   - <b>WRG-11</b> ----------------------------
<b>WW      WW  RR    RR  GG      </b>   Role ....... Solo security researcher
<b>WW  WW  WW  RRRRRR    GG  GGGG</b>   Focus ...... Missing authorization
<b>WWWW  WWWW  RR  RR    GG    GG</b>   Detection .. Sigma, Semgrep, Nuclei
<b>WW      WW  RR    RR    GGGGGG</b>   Reports .... Private, coordinated

- <b>Track record</b> -------------------------------------------------------
Advisories ...... 9 published, 1 with a CVE
CVE credit ...... 1 more, <a href="https://www.cve.org/CVERecord?id=CVE-2026-92815">changedetection.io CVE-2026-92815</a>
Sigma rules ..... 421 in 16 categories
Nuclei .......... 4 templates merged upstream
Vendor credit ... 1, <a href="https://usezn.com/security/">zn SEC-2026-01</a>

- <b>Latest advisories</b> --------------------------------------------------
Dec 2026  <a href="https://github.com/openathleteorg/openathlete/security/advisories/GHSA-228h-xmq3-j7h4">OpenAthlete</a>  Calendar socket showed other athletes&#x27; updates
Dec 2026  <a href="https://github.com/mpkasp/django-bom/security/advisories/GHSA-qcjm-jfg5-8847">Django BOM</a>   Users could edit another organization&#x27;s parts
Dec 2026  <a href="https://github.com/walidboulanouar/freefall/security/advisories/GHSA-qcrv-qggf-c95c">Freefall</a>     Windows deny list missed command variants
Dec 2026  <a href="https://github.com/Agenta-AI/agenta/security/advisories/GHSA-rvr2-7mqv-j3g9">Agenta</a>       Viewers could read stored LLM provider keys
Dec 2026  <a href="https://github.com/openathleteorg/openathlete/security/advisories/GHSA-9g8m-3434-chjh">OpenAthlete</a>  Garmin webhook accepted unsigned requests
Aug 2026  <a href="https://github.com/OneUptime/oneuptime/security/advisories/GHSA-wc96-jm46-37hh">OneUptime</a>    Resend-code route skipped the ownership check

Full list ....... <a href="RECORDS.md">RECORDS.md <img src="assets/cursor.svg" alt="" height="14"></a>
</pre>

<details>
<summary><code>advisories</code> what was wrong, and what fixed it</summary>

<pre>
<a href="https://github.com/openathleteorg/openathlete/security/advisories/GHSA-228h-xmq3-j7h4">GHSA-228h-xmq3-j7h4</a>  <b>OpenAthlete</b>, Medium 4.3
  The live calendar socket let any signed-in account join another
  athlete&#x27;s room without checking access. It could then receive that
  athlete&#x27;s calendar events, such as training load results. Nothing
  could be changed. Ugur Celik (ucsurf) reported it independently.
  CWE-639, fixed in 1.17.0

<a href="https://github.com/mpkasp/django-bom/security/advisories/GHSA-qcjm-jfg5-8847">GHSA-qcjm-jfg5-8847</a>  <b>Django BOM</b>, High 8.8
  Many views checked the user&#x27;s role in their own organization but
  loaded the record by its ID without checking which organization
  owned it. A signed-in user could read bills of materials and edit or
  delete parts that belonged to another organization. Where sign-up
  was open, anyone could do this.
  CWE-352, CWE-639, CWE-862, fixed in 1.391

<a href="https://github.com/walidboulanouar/freefall/security/advisories/GHSA-qcrv-qggf-c95c">GHSA-qcrv-qggf-c95c</a>  <b>Freefall</b>, Low
  The Windows deny list missed variants of commands it already denied,
  such as iex(...) and powershell -ec. When the safety gate fell back
  to its offline check, those lines could run in a focused terminal
  with no confirmation.
  CWE-184, fixed in 0.3.0

<a href="https://github.com/Agenta-AI/agenta/security/advisories/GHSA-rvr2-7mqv-j3g9">GHSA-rvr2-7mqv-j3g9</a>  <b>Agenta</b>, Medium 6.5
  The read-only Viewer role could read the stored LLM provider API
  keys in plaintext. When I reported it, the sibling API-key
  permission started at Developer.
  CWE-200, CWE-269, fixed in 0.133.3

<a href="https://github.com/openathleteorg/openathlete/security/advisories/GHSA-9g8m-3434-chjh">GHSA-9g8m-3434-chjh</a>  <b>OpenAthlete</b>, Medium 4.8
  The Garmin webhook took unsigned bodies, though the Polar and Suunto
  webhooks in the same module verify theirs. Anyone who knew a user&#x27;s
  Garmin ID could revoke the link or write activities into their
  calendar.
  CWE-306, fixed after 1.12.1

<a href="https://github.com/OneUptime/oneuptime/security/advisories/GHSA-wc96-jm46-37hh">GHSA-wc96-jm46-37hh</a>  <b>OneUptime</b>, Low 3.1
  The incoming-call resend-code route skipped the ownership check its
  SMS and call siblings enforce. Same class as CVE-2026-30959, on a
  channel that fix did not cover.
  CWE-862, fixed in 12.0.0

<a href="https://www.cve.org/CVERecord?id=CVE-2026-92815">CVE-2026-92815</a>  <b>changedetection.io</b>, High 7.5, Sep 2026
  The Goto URL browser step was not checked against internal
  addresses, so a watch could open them in the server&#x27;s browser and
  save the response. Versions before 0.60.1 are affected. Credited as
  a finder together with George Chen.

<a href="https://usezn.com/security/">SEC-2026-01</a>  <b>zn</b>, High, Sep 2026
  Control-plane endpoints checked the tenant key but not its role, so
  non-admin keys could alter policy or consensus state. Credited on
  the vendor&#x27;s Security Hall of Fame.
</pre>

</details>

<details>
<summary><code>templates</code> 4 merged into projectdiscovery/nuclei-templates</summary>

<pre>
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16345">#16345</a>  <b>Tautulli ≤ 2.16.1</b>, CVE-2026-31831, Jul 2026
  Unauthenticated Path Traversal

<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16335">#16335</a>  <b>SiYuan ≤ v3.6.1</b>, CVE-2026-33476, Jun 2026
  Unauthenticated Path Traversal

<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16346">#16346</a>  <b>changedetection.io ≤ 0.52.9</b>, CVE-2026-25527, Jun 2026
  Unauthenticated Path Traversal

<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16333">#16333</a>  <b>Milvus</b>, CVE-2026-26190, Jun 2026
  Unauthenticated Metrics Port API Access
</pre>

</details>

<details>
<summary><code>sigma</code> 421 rules by category</summary>

<pre>
█ = 2 rules. By status: 383 experimental, 38 test, none stable.

initial access        ███████████████████████████████████▌ 71
execution             ████████████████████████████ 56
impact                ███████████████████████████▌ 55
credential access     ████████████████████▌ 41
command and control   ███████████████▌ 31
stealth               ███████████████▌ 31
persistence           ██████████████▌ 29
collection            █████████████ 26
privilege escalation  ████████▌ 17
defense impairment    ███████ 14
exfiltration          ██████▌ 13
code review           ████▌ 9
discovery             ████▌ 9
lateral movement      ████▌ 9
resource development  ████ 8
reconnaissance        █ 2
</pre>

</details>

<details>
<summary><code>projects</code> 6 public repositories, 2 live demos</summary>

<pre>
<a href="https://github.com/WRG-11/mcp-objauthz-lab">mcp-objauthz-lab</a> ........ Vulnerable MCP server lab with Semgrep rules
<a href="https://github.com/WRG-11/wrg-sigma-rules">wrg-sigma-rules</a> ......... The Sigma corpus above
<a href="https://github.com/WRG-11/devguard-scan">devguard-scan</a> ........... Secret scanner for browser and CI, <a href="https://wrg-11.github.io/devguard-scan/">demo</a>
<a href="https://github.com/WRG-11/ai-security-toolkit">ai-security-toolkit</a> ..... AI/LLM security tools, labs, writeups, <a href="https://wrg-11-prompt-injection-detector.static.hf.space">demo</a>
<a href="https://github.com/WRG-11/osint-trust-envelope">osint-trust-envelope</a> .... Confidence labels for OSINT results
<a href="https://github.com/WRG-11/desktop-automation-mcp">desktop-automation-mcp</a> .. MCP server limited to approved windows
</pre>

</details>

Contact: winstonrgsocial@gmail.com
