# WinstonRedGuard (WRG-11)

<pre>
<b>WW      WW  RRRRRR      GGGGGG</b>  - <b>WRG-11</b> ---------------------------------------------------
<b>WW      WW  RR    RR  GG      </b>  Role .................... Solo security researcher
<b>WW  WW  WW  RRRRRR    GG  GGGG</b>  Focus ................... Missing authorization, BOLA/IDOR
<b>WWWW  WWWW  RR  RR    GG    GG</b>  Disclosure .............. Coordinated, via private reports
<b>WW      WW  RR    RR    GGGGGG</b>  Detection ............... Sigma rules, Semgrep, Nuclei
                                Languages ............... Python, JavaScript
authorization bugs              - <b>Contact</b> --------------------------------------------------
AI/LLM security                 Email ................... <a href="mailto:winstonrgsocial@gmail.com">winstonrgsocial@gmail.com</a>
detection rules                 Vulnerability reports ... Privately, on each project repo
                                - <b>Track record</b> ---------------------------------------------
                                Published advisories .... 6 (1 with a CVE)
                                Vendor acknowledgements . 1
                                Nuclei templates merged . 4
                                Open-source projects .... 6
                                Sigma rules ............. <!--SIGMA_RULES_START-->300<!--SIGMA_RULES_END--> across <!--SIGMA_TACTICS_START-->16<!--SIGMA_TACTICS_END--> categories
                                Verification ............ Each ID below links to its record

- <b>What I look for</b> --------------------------------------------------------------------------
The unguarded sibling ... An endpoint, flow or action that skips the check its neighbor
                          enforces. Each advisory below names the guarded neighbor.

- <b>Published advisories</b> ---------------------------------------------------------------------
<a href="https://github.com/Agenta-AI/agenta/security/advisories/GHSA-rvr2-7mqv-j3g9">GHSA-rvr2-7mqv-j3g9</a> ..... <b>Agenta</b>: the read-only Viewer role could read the stored LLM
                          provider API keys in plaintext, though the sibling API-key
                          permission is held back for Developer and above.
                          CWE-200, Medium, fixed in 0.133.3, Dec 2026

<a href="https://github.com/openathleteorg/openathlete/security/advisories/GHSA-9g8m-3434-chjh">GHSA-9g8m-3434-chjh</a> ..... <b>OpenAthlete</b>: the Garmin webhook took unsigned bodies, though the
                          Polar and Suunto webhooks in the same module verify theirs.
                          Anyone who knew a user&#x27;s Garmin ID could revoke the link or
                          write activities into their calendar.
                          CWE-306, Medium, fixed after 1.12.1, Dec 2026

<a href="https://github.com/OneUptime/oneuptime/security/advisories/GHSA-wc96-jm46-37hh">GHSA-wc96-jm46-37hh</a> ..... <b>OneUptime</b>: the incoming-call resend-code route skipped the
                          ownership check its SMS and call siblings enforce. Same class
                          as <a href="https://github.com/advisories/GHSA-cw6x-mw64-q6pv">CVE-2026-30959</a>, on a channel that fix did not cover.
                          CWE-862, Low, fixed in 12.0.0, Aug 2026

<a href="https://github.com/Jexactyl/Jexactyl/security/advisories/GHSA-9xwv-p7r5-5h5p">GHSA-9xwv-p7r5-5h5p</a> ..... <b>Jexactyl</b>: the free-billing order endpoint took a server ID with
<a href="https://www.cve.org/CVERecord?id=CVE-2026-107854">CVE-2026-107854</a>           no ownership check, though the paid flow had one. With billing
                          enabled, any logged-in user could renew or unsuspend another
                          tenant&#x27;s server.
                          CWE-639, Medium, fixed in 4.0.5, Jul 2026

<a href="https://github.com/pelican-dev/panel/security/advisories/GHSA-43h8-3896-wqv5">GHSA-43h8-3896-wqv5</a> ..... <b>Pelican</b>: 6 of the 14 mount endpoints in the Application API
                          skipped the ACL check the other 8 enforce, so an API key scoped
                          mounts: none could still call them.
                          CWE-862, Medium, fixed in 1.0.0-beta35, Jul 2026

<a href="https://github.com/pelican-dev/panel/security/advisories/GHSA-4wxv-r46p-w2f9">GHSA-4wxv-r46p-w2f9</a> ..... <b>Pelican</b>: the admin panel&#x27;s Suspend all and Unsuspend all actions
                          ran with no permission check, while a column in the same
                          component was gated. Any admin who could open a user&#x27;s page
                          could suspend or unsuspend every server of that user.
                          CWE-862, Medium, fixed in 1.0.0-beta35, Jul 2026

- <b>Vendor acknowledgement</b> -------------------------------------------------------------------
<a href="https://usezn.com/security/">SEC-2026-01</a> ............. <b>zn</b> (the local security layer for coding agents): control-plane
                          endpoints checked the tenant key but not its role, so non-admin
                          keys could alter policy or consensus state.
                          High, Sep 2026, credited on the vendor&#x27;s Security Hall of Fame

- <b>Merged upstream</b> --------------------------------------------------------------------------
Detection templates ..... merged into <a href="https://github.com/projectdiscovery/nuclei-templates">projectdiscovery/nuclei-templates</a>
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16345">#16345</a> .................. <b>Tautulli</b> ≤ 2.16.1, unauthenticated path traversal
                          CVE-2026-31831, merged Jul 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16335">#16335</a> .................. <b>SiYuan</b> ≤ v3.6.1, unauthenticated path traversal
                          CVE-2026-33476, merged Jun 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16346">#16346</a> .................. <b>changedetection.io</b> ≤ 0.52.9, unauthenticated path traversal
                          CVE-2026-25527, merged Jun 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16333">#16333</a> .................. <b>Milvus</b>, unauthenticated access to the metrics port API
                          CVE-2026-26190, merged Jun 2026

- <b>Open source</b> ------------------------------------------------------------------------------
<a href="https://github.com/WRG-11/mcp-objauthz-lab">mcp-objauthz-lab</a> ........ The same bug class as a lab: a vulnerable-by-design MCP server
                          where every scenario has a vulnerable and a fixed build, plus
                          Semgrep rules that find the same shapes in MCP server code. MIT
<a href="https://github.com/WRG-11/wrg-sigma-rules">wrg-sigma-rules</a> ......... <!--SIGMA_RULES_START-->300<!--SIGMA_RULES_END--> Sigma rules across <!--SIGMA_TACTICS_START-->16<!--SIGMA_TACTICS_END--> categories (the ATT&amp;CK tactics plus
                          code review) for ransomware, threat actors and vulnerabilities
                          in AI/LLM apps and MCP servers; none marked stable. MIT
Live demos .............. <a href="https://wrg-11.github.io/devguard-scan/">devguard-scan in the browser</a>, <a href="https://wrg-11-prompt-injection-detector.static.hf.space">prompt injection detector</a>
Also pinned ............. <a href="https://github.com/WRG-11/devguard-scan">devguard-scan</a>, <a href="https://github.com/WRG-11/ai-security-toolkit">ai-security-toolkit</a>, <a href="https://github.com/WRG-11/osint-trust-envelope">osint-trust-envelope</a>,
                          <a href="https://github.com/WRG-11/desktop-automation-mcp">desktop-automation-mcp</a>
</pre>
