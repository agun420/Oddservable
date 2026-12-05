# Oddservable — Pipeline Map

The shared assurance document. Every pipeline in the system is listed here with its owner, inputs, outputs, the check that verifies it, and the flag it raises when broken. If a pipeline is not on this map, it does not exist. If it is on this map, it has a check.

**Standing rule of the map:** the goal is not zero fails. The goal is zero *silent* fails — every pipeline either produces its expected artifact on schedule or raises a named flag within a day.

---

## Standing rules

### RECEIPTS RULE
A handoff is complete only when the receiver confirms the artifact — commit SHA, file size, exit code, or hash. Never on message-sent. (Origin: the neuro-style pilot files were "sent" to Jarvis and never arrived; the failure surfaced only when he flagged it days later.)

### RECONCILIATION RULE
Verification compares live end-states — the platforms themselves — not reports about them. (Origin: Ep 16's missing site page. The audit checked publish reports; nobody compared the channel's actual video list against the site, so the gap stayed invisible.)

### SINGLE-WRITER RULE
Shared job bodies and shared documents have one writer at a time. Every edit is built from the LIVE body — never from a cached or parallel copy — and an edit counts as done only when its presence is verified on the live body after the save. (Origin: Dec 5, 2026 — two parallel edits to Jarvis's production job ran from the same stale body copy and the No Dead Frame save overwrote the follow-cue insertion. Jarvis caught it by reading the live job body back, repaired it, and verified both insertions present once on the live body.)

---

## 1. Episode production — Jarvis

| | |
|---|---|
| **Purpose** | Turn the slate into staged, gate-passing episodes |
| **Owner** | Jarvis (producer) |
| **Inputs** | Release Assignment slate; claim log (two-source rule); topic bank; desk system (writer pass + ChatGPT creative + Claude precision + Gemini market + premium refinement = 5 calls per episode, about 40 per week) |
| **Outputs** | Staged episode (script, voice, render) + production report with gate numbers |
| **Check** | Production report carries the gate numbers line by line: Title Formula at least 16/20, Script & Voice Formula at least 16/20 with no axis under 3, pace floor 132 WPM narration-span, loudness −14.0 LUFS-I ±0.5 / −1.0 dBTP, claim-log mapping for every animated step |
| **Flag** | Any gate number missing or below floor in the report = episode is not staged, whatever the report's prose says |
| **Standing rulings** | Reconciliation (claim-log check, scorecard, split-to-owner) stays producer-side permanently — checklist item 65. It is the enforcement point of the two-source rule and never migrates to a desk. Desk model names are read from the live sessions and recorded in `files/desk-spec-2026-12-05.md` before any migration costing |

## 2. Mechanism in Motion / motion-kit — Jarvis builds, Habibi audits

| | |
|---|---|
| **Purpose** | Every mechanism is shown moving, not just narrated — rendered from JSON config, never per-episode code |
| **Owner** | Jarvis (production); Habibi (kit audit) |
| **Inputs** | motion-kit in this repo under `motion-kit/`, commit-pinned (adopted at commit 91a515d; reference config at `motion-kit/examples/ears27.json`); production plate generated per STYLE.md; landmarks placed from the debug overlay |
| **Outputs** | Silent visual track per episode |
| **Check** | `tests/check.py` exits 0 on the installed kit; hold parity exact by framemd5; **muted phone-size staging gate per episode** — with sound off at phone size, a viewer can follow what moves, where it goes, and where it ends. Per-episode added minutes and tokens reported against baseline |
| **Flag** | Kit commit in production differs from the pinned commit without an audit note; an episode staged without the muted-test result |
| **Standing caveats** | Hold engages only on a settled frame, never mid-motion. If plate generation is blocked, Jarvis asks Habibi for the filed plate and landmarks — the fixture stand-in is never substituted silently. First production use: Ep 27, "Why do your ears pop?" |

## 3. Publish — Jarvis

| | |
|---|---|
| **Purpose** | A staged episode goes live on all surfaces, correctly linked |
| **Owner** | Jarvis |
| **Inputs** | Staged episode; slate date; page-data block (see pipeline 4) |
| **Outputs** | Live posts on YouTube, TikTok, Instagram, Facebook, Pinterest + Quora answer; publish report |
| **Check** | Publish report §4 items, confirmed not asserted: Related Video set both directions; pinned comment carrying the claim-log bonus fact plus the vote line; correct playlist; AI label on where the platform requires it. Habibi's daily audit independently samples the live posts |
| **Flag** | Any §4 item absent from the live post (not the report) = publish incomplete |

## 4. Site pages — Habibi

| | |
|---|---|
| **Purpose** | Every published episode gets its page on oddservable.com the same day it publishes |
| **Owner** | Habibi |
| **Inputs** | Jarvis's page-data block per episode (number + date, exact question, YouTube ID, mechanism one-liner, full answer text, payoff quote, sources with claim IDs, topic hub) — per `UPDATE-PROTOCOL.md` |
| **Outputs** | Episode page; hub card + ItemList entry; two-way cross-links; sitemap.xml and llms.txt entries; Mind Teaser question; homepage episodes-array + dropdown entry |
| **Check** | **Reconciliation:** the channel's actual published video list is compared against `episodes/`, sitemap.xml, and llms.txt. Any published episode with no page is flagged **by name** in the daily audit |
| **Flag — CLOSED** | **Ep 16, "Why do LED lights look cold?" (Dis-TflePS4, published Dec 2, 2026) — CLOSED Dec 5, 2026.** The page is built and verified live at https://oddservable.com/episodes/why-do-led-lights-look-cold/. Jarvis's page-data block was received via repo commit 0bef803 (previously never supplied — the flag's original cause) |

## 5. Homepage state — Habibi

| | |
|---|---|
| **Purpose** | The homepage reflects the channel's current state |
| **Owner** | Habibi |
| **Inputs** | Latest published episode; live Kit form URL |
| **Outputs** | "Today's Why" hero = the latest episode; archive dropdown and discovery counter current; newsletter button pointing at the live form |
| **Check** | Live fetch comparison: hero episode vs the channel's latest publish; newsletter button href vs `https://oddservable.kit.com/40ca567de8` |
| **Flag** | Hero older than the latest publish, counter mismatch, or a stale form URL (the retired bygone-daily.kit.com address must appear nowhere on the site) |

## 6. Social identity — Jarvis

| | |
|---|---|
| **Purpose** | Every platform presents the same brand: Oddservable Science |
| **Owner** | Jarvis |
| **Inputs** | Brand lock: display name Oddservable Science; gold "?" on black; tagline ONE WHY A DAY |
| **Outputs** | YouTube, Instagram, Pinterest at @oddservable — correct. Facebook Page display name Oddservable Science — correct; Page URL stays facebook.com/bygonedaily until the username eligibility gate opens (retry exact "Oddservable" at most weekly) |
| **Check** | Weekly health page verifies each platform's live display name, handle, avatar, and website link |
| **Flags** | **TikTok:** CLOSED Dec 5, 2026 — profile completed as Oddservable Science. **Spotify:** CLOSED Dec 3, 2026 — show renamed from "Bygone Daily" to Oddservable Science. **Facebook:** CLOSED Dec 1, 2026 — Page website link set to https://oddservable.com. **Pinterest:** BLOCKED (platform-side, not an open task) — website field retried twice with a fresh re-open; each save returned "Profile saved!" but the field immediately reverted to http despite live HTTPS. Revisit only if Pinterest fixes the field |

## 7. Merch — Printify

| | |
|---|---|
| **Purpose** | The store sells the six live products; site links earn and resolve |
| **Owner** | Owner (account, affiliate enrolment); Habibi (site links) |
| **Inputs** | Printify Pop-Up Store `oddservable-science.printify.me` (account mehedih.khan@gmail.com; Stripe verified Dec 2, 2026 — store is sellable) |
| **Outputs** | 6 products live, all black: Wordmark Tee $27, Wordmark Hoodie $45, Onion Tee $27, Onion Hoodie $45, Firefly Tee $27, Firefly Hoodie $45 |
| **Check** | Store returns live product pages (no "coming soon"); every product link on /shop/ resolves to its product |
| **Flag** | Any product delisted, repriced, or unreachable from /shop/. Affiliate enrolment (Impact, CJ, Amazon Associates) is the owner's open step — links are plain merchant links until his IDs arrive |

## 8. Support — Buy Me a Coffee

| | |
|---|---|
| **Purpose** | Supporters can pay; the owner can withdraw |
| **Owner** | Owner (withdrawal gate); Habibi (site page) |
| **Inputs** | `buymeacoffee.com/oddservable` — profile complete Dec 3, 2026; coffee price $5; Stripe instant payout connected |
| **Outputs** | /support/ page with the live coffee button |
| **Check** | Public BMC page live with correct name, avatar, and price; /support/ button resolves to it |
| **Flag — OPEN** | Withdrawal gate is the owner's step: BMC first-payout "Submit for review" form + updated social links before any money can be withdrawn. Supporters can already pay; nothing for Jarvis or Habibi to file |

## 9. Newsletter — Kit

| | |
|---|---|
| **Purpose** | Email capture for "One Why a Day" |
| **Owner** | Owner (account); Habibi (site link) |
| **Inputs** | Kit account (deshiiiptv@gmail.com); form "One Why a Day", UID 40ca567de8 |
| **Outputs** | Live form at `https://oddservable.kit.com/40ca567de8`; homepage newsletter section linking out to it |
| **Check** | Form URL returns 200; homepage href matches it exactly |
| **Flag** | Form down, or any site surface still pointing at the retired bygone-daily subdomain. Inline embed is deferred by the owner (Kit password reset is the unblock) — the button version is the intended state, not a defect |

## 10. Audit & health — Habibi

| | |
|---|---|
| **Purpose** | Independent verification that pipelines 1–9 are in their intended end-states |
| **Owner** | Habibi |
| **Inputs** | The platforms themselves (channel listing, live site, store, form, profiles) — never reports alone |
| **Outputs** | Daily audit (10:30 AM ET): episode checks + site-freshness reconciliation. Weekly health page: green/red per pipeline from live checks, red items named with owners |
| **Check** | The audit's own discipline: a published episode with no page, a stale hero, a wrong name on any platform must appear as a named flag within one audit cycle of occurring |
| **Flag** | A discrepancy found by anyone that the audit did not flag first = the audit's check for that pipeline gets strengthened, and the miss is logged |

## 11. ALMOST DEAD — Habibi (separate series)

| | |
|---|---|
| **Purpose** | Animated founder origin stories under the same map discipline |
| **Owner** | Habibi; owner judges pilots |
| **Inputs** | Series bible (`ALMOST DEAD - Series Bible.docx`); pilot spec (`PILOT-SPEC.md`); verified fact anchors per episode |
| **Outputs** | Episodes with build logs as receipts (test integrity, timings, deviations all logged) |
| **Check** | Build-log receipts per render: identical narration/score/runtime across A/B arms; still-beat verification; cost per 30s measured |
| **Flag — OPEN** | Ep 2 motion-comic pilot (pilot-a.mp4 vs pilot-b.mp4) awaits the owner's A/B verdict. No Ep 2 production before it. Series voice ID is unrecorded in Ep 1's files — Phase 3 (voice lock) closes this |

---

*Maintained by Habibi. Changes land by commit to this file on both main and gh-pages; a change to any pipeline's check is a map change first, a habit second.*
