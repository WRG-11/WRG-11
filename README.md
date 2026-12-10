# WinstonRedGuard (WRG-11)

<pre>
WW      WW  RRRRRR      GGGGGG  - WRG-11 -----------------------------------------------
WW      WW  RR    RR  GG        Role .................... Solo security researcher
WW  WW  WW  RRRRRR    GG  GGGG  Focus ................... Authorization bugs, AI/LLM security
WWWW  WWWW  RR  RR    GG    GG  Detection ............... Sigma rules, Semgrep, Nuclei
WW      WW  RR    RR    GGGGGG  Protocols ............... MCP
                                Languages ............... Python, JavaScript
authorization bugs              - Contact ----------------------------------------------
AI/LLM security                 Email ................... <a href="mailto:winstonrgsocial@gmail.com">winstonrgsocial@gmail.com</a>
detection rules                 Security reports ........ Private, via each project repo
                                - Track record -----------------------------------------
                                Published advisories .... 4 (1 with a CVE)
                                Nuclei templates merged . 4
                                Open-source projects .... 6
                                Sigma rules ............. <!--SIGMA_RULES_START-->294<!--SIGMA_RULES_END--> across <!--SIGMA_TACTICS_START-->16<!--SIGMA_TACTICS_END--> categories
                                Verification ............ Each ID below links to its record

- Published advisories -----------------------------------------------------------------
<a href="https://github.com/OneUptime/oneuptime/security/advisories/GHSA-wc96-jm46-37hh">GHSA-wc96-jm46-37hh</a> ..... OneUptime: Verification-code resend lacks an ownership check
                          CWE-862, Low, Aug 2026
<a href="https://github.com/Jexactyl/Jexactyl/security/advisories/GHSA-9xwv-p7r5-5h5p">GHSA-9xwv-p7r5-5h5p</a> ..... Jexactyl: Free-billing flow lacks an ownership check
                          CWE-639, Medium, Jul 2026, <a href="https://www.cve.org/CVERecord?id=CVE-2026-107854">CVE-2026-107854</a>
<a href="https://github.com/pelican-dev/panel/security/advisories/GHSA-43h8-3896-wqv5">GHSA-43h8-3896-wqv5</a> ..... Pelican: Application API mounts bypass the ACL scope
                          CWE-862, Medium, Jul 2026
<a href="https://github.com/pelican-dev/panel/security/advisories/GHSA-4wxv-r46p-w2f9">GHSA-4wxv-r46p-w2f9</a> ..... Pelican: Bulk suspend and unsuspend actions lack authorization
                          CWE-862, Medium, Jul 2026
Note .................... The OneUptime finding is in incoming call numbers, the sibling
                          channel that the <a href="https://github.com/advisories/GHSA-cw6x-mw64-q6pv">CVE-2026-30959</a> fix sweep left uncovered.

- Vendor acknowledgement ---------------------------------------------------------------
<a href="https://usezn.com/security/">SEC-2026-01</a> ............. zn (the local security layer for coding agents): control-plane
                          authorization gap on policy and consensus handlers; missing
                          function-level checks let non-admin tenant keys alter policy
                          or consensus state
                          High, Sep 2026, credited on the vendor&#x27;s Security Hall of Fame

- Merged upstream ----------------------------------------------------------------------
Detection templates ..... projectdiscovery/nuclei-templates
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16345">#16345</a> .................. Tautulli ≤ 2.16.1, unauthenticated path traversal
                          CVE-2026-31831, Jul 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16335">#16335</a> .................. SiYuan ≤ v3.6.1, unauthenticated path traversal
                          CVE-2026-33476, Jun 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16346">#16346</a> .................. changedetection.io ≤ 0.52.9, unauthenticated path traversal
                          CVE-2026-25527, Jun 2026
<a href="https://github.com/projectdiscovery/nuclei-templates/pull/16333">#16333</a> .................. Milvus, unauthenticated metrics port
                          CVE-2026-26190, Jun 2026

- Open source --------------------------------------------------------------------------
<a href="https://github.com/WRG-11/wrg-sigma-rules">wrg-sigma-rules</a> ......... <!--SIGMA_RULES_START-->294<!--SIGMA_RULES_END--> Sigma rules across <!--SIGMA_TACTICS_START-->16<!--SIGMA_TACTICS_END--> categories (the ATT&amp;CK tactics plus
                          code review), none marked stable, MIT
<a href="https://github.com/WRG-11/mcp-objauthz-lab">mcp-objauthz-lab</a> ........ Vulnerable-by-design MCP server for learning object-level and
                          cross-tenant authorization bugs (BOLA/IDOR), MIT
Also pinned ............. <a href="https://github.com/WRG-11/devguard-scan">devguard-scan</a>, <a href="https://github.com/WRG-11/ai-security-toolkit">ai-security-toolkit</a>,
                          <a href="https://github.com/WRG-11/osint-trust-envelope">osint-trust-envelope</a> (MIT),
                          <a href="https://github.com/WRG-11/desktop-automation-mcp">desktop-automation-mcp</a> (Apache-2.0)
</pre>
