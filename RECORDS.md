# Records

Every published advisory, merged detection template, CVE credit and vendor credit. Reports still in coordinated disclosure are not listed or counted.

## Published advisories (9)

| Published | Finding | Weakness | Severity | Fix |
|---|---|---|---|---|
| Dec 2026 | OpenAthlete: The live calendar socket let any signed-in account join another athlete's room without checking access. It could then receive that athlete's calendar events, such as training load results. Nothing could be changed. Ugur Celik (ucsurf) reported it independently.<br>[GHSA-228h-xmq3-j7h4](https://github.com/openathleteorg/openathlete/security/advisories/GHSA-228h-xmq3-j7h4) | CWE-639 | Medium 4.3 | fixed in 1.17.0 |
| Dec 2026 | Django BOM: Many views checked the user's role in their own organization but loaded the record by its ID without checking which organization owned it. A signed-in user could read bills of materials and edit or delete parts that belonged to another organization. Where sign-up was open, anyone could do this.<br>[GHSA-qcjm-jfg5-8847](https://github.com/mpkasp/django-bom/security/advisories/GHSA-qcjm-jfg5-8847) | CWE-352, CWE-639, CWE-862 | High 8.8 | fixed in 1.391 |
| Dec 2026 | Freefall: The Windows deny list missed variants of commands it already denied, such as iex(...) and powershell -ec. When the safety gate fell back to its offline check, those lines could run in a focused terminal with no confirmation.<br>[GHSA-qcrv-qggf-c95c](https://github.com/walidboulanouar/freefall/security/advisories/GHSA-qcrv-qggf-c95c) | CWE-184 | Low | fixed in 0.3.0 |
| Dec 2026 | Agenta: The read-only Viewer role could read the stored LLM provider API keys in plaintext. When I reported it, the sibling API-key permission started at Developer.<br>[GHSA-rvr2-7mqv-j3g9](https://github.com/Agenta-AI/agenta/security/advisories/GHSA-rvr2-7mqv-j3g9) | CWE-200, CWE-269 | Medium 6.5 | fixed in 0.133.3 |
| Dec 2026 | OpenAthlete: The Garmin webhook took unsigned bodies, though the Polar and Suunto webhooks in the same module verify theirs. Anyone who knew a user's Garmin ID could revoke the link or write activities into their calendar.<br>[GHSA-9g8m-3434-chjh](https://github.com/openathleteorg/openathlete/security/advisories/GHSA-9g8m-3434-chjh) | CWE-306 | Medium 4.8 | fixed after 1.12.1 |
| Aug 2026 | OneUptime: The incoming-call resend-code route skipped the ownership check its SMS and call siblings enforce. Same class as CVE-2026-30959, on a channel that fix did not cover.<br>[GHSA-wc96-jm46-37hh](https://github.com/OneUptime/oneuptime/security/advisories/GHSA-wc96-jm46-37hh) | CWE-862 | Low 3.1 | fixed in 12.0.0 |
| Jul 2026 | Jexactyl: The free-billing order endpoint took a server ID with no ownership check, though the paid flow had one. With billing enabled, any logged-in user could renew or unsuspend another tenant's server.<br>[GHSA-9xwv-p7r5-5h5p](https://github.com/camwhi-te/jex/security/advisories/GHSA-9xwv-p7r5-5h5p)<br>[CVE-2026-107854](https://www.cve.org/CVERecord?id=CVE-2026-107854) | CWE-639 | Medium 5.4 | fixed in 4.0.5 |
| Jul 2026 | Pelican: 6 of the 14 mount endpoints in the Application API skipped the ACL check the other 8 enforce, so an API key scoped mounts: none could still call them.<br>[GHSA-43h8-3896-wqv5](https://github.com/pelican/panel/security/advisories/GHSA-43h8-3896-wqv5) | CWE-862 | Medium 4.7 | fixed in 1.0.0-beta35 |
| Jul 2026 | Pelican: The admin panel's Suspend all and Unsuspend all actions ran with no permission check, while a column in the same component was gated. Any admin who could open a user's page could suspend or unsuspend every server of that user.<br>[GHSA-4wxv-r46p-w2f9](https://github.com/pelican/panel/security/advisories/GHSA-4wxv-r46p-w2f9) | CWE-862 | Medium 5.5 | fixed in 1.0.0-beta35 |

## Merged detection templates (4)

| Merged | Template | Pull request |
|---|---|---|
| Jul 2026 | CVE-2026-31831 (Tautulli ≤ 2.16.1 - Unauthenticated Path Traversal) | [nuclei-templates #16345](https://github.com/projectdiscovery/nuclei-templates/pull/16345) |
| Jun 2026 | CVE-2026-33476 (SiYuan ≤ v3.6.1 - Unauthenticated Path Traversal) | [nuclei-templates #16335](https://github.com/projectdiscovery/nuclei-templates/pull/16335) |
| Jun 2026 | CVE-2026-25527 (changedetection.io ≤ 0.52.9 - Unauthenticated Path Traversal) | [nuclei-templates #16346](https://github.com/projectdiscovery/nuclei-templates/pull/16346) |
| Jun 2026 | CVE-2026-26190 (Milvus - Unauthenticated Metrics Port API Access) | [nuclei-templates #16333](https://github.com/projectdiscovery/nuclei-templates/pull/16333) |

## CVE credits (1)

| Published | Finding | Severity | Record |
|---|---|---|---|
| Sep 2026 | changedetection.io: The Goto URL browser step was not checked against internal addresses, so a watch could open them in the server's browser and save the response. Versions before 0.60.1 are affected. Credited as a finder together with George Chen. | High 7.5 | [CVE-2026-92815](https://www.cve.org/CVERecord?id=CVE-2026-92815) |

## Vendor credits (1)

| Published | Finding | Severity | Record |
|---|---|---|---|
| Sep 2026 | zn: Control-plane endpoints checked the tenant key but not its role, so non-admin keys could alter policy or consensus state. Credited on the vendor's Security Hall of Fame. | High | [SEC-2026-01](https://usezn.com/security/) |
