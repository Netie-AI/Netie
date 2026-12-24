# PRD-002 - Space mobile: scan, notes, sign and open any file on the phone

**Product:** Space (mobile) - `apps/scan/web` in `Netie-AI/Space-mobile`
**Owner:** founder
**Status:** draft - sliced into one epic (Space-mobile) with 7 tickets
**Repos in scope:** `Netie-AI/Space-mobile` (app), `jian-hong/claude-history` (NAS deploy and Home launcher entry)
**Created:** 2026-12-18 (MYT)

**Naming:** "Space" here is the phone side of Space (desktop is PRD-001). Not DMS Spaces.

---

## 1. Press release

### Scan, write and sign on the phone, and open any file, with your own NAS behind it

**Problem (founder words, 18 Dec 2026):** the scanner still loses to CamScanner and to the scanner built into the iPhone;
dragging one crop point moved the others; it is not clear what each mode does. Wants everything CamScanner has,
note taking as smooth as Notability where messy writing becomes clean typed text and formulas, signatures, and the
phone app to be a native DropConvert and Space: every file can be opened, converted and configured.

**Solution:** one codebase, two shells: the NAS web app (today) and a native iPhone build (Capacitor) that adds
Apple's own document camera, text recognition and Pencil ink. Files are converted by DropConvert running on the NAS
(DropConvert PRD-001).

---

## 2. Decisions taken (founder, 18 Dec 2026)

- Both shells from one codebase.
- Handwriting and formulas to typed text: Claude only, through the NAS shim. A note marked Work (employer) is never
  sent (standing rule: employer work files stay on the NAS, never outside AI).
- Converting files happens in DropConvert on the NAS, not on the phone.
- Built as parallel tickets under one epic (WIP law: this epic plus the DropConvert epic = two in flight).

## 3. Tickets (one epic)

1. Capture parity with CamScanner: batch and book mode, page order, retake, auto capture.
2. Output parity: searchable PDF (text layer), compress, password, page size, export to Word and Excel.
3. Notes: smooth ink (pressure, palm rejection), pages, lasso, and "make it typed" (text and LaTeX) via Claude.
4. Signatures: draw, keep several, lift from paper, place and size on any page or PDF, date and initials.
5. PDF workbench: open any PDF, reorder, rotate, delete, insert, fill forms, annotate, save.
6. Files: open any file, convert through DropConvert on the NAS, view Markdown and tables, set convert options.
7. Native iPhone shell: VisionKit camera, Vision text, PencilKit, built on the founder's Mac with a free Apple ID.

## 4. Out of scope

- A second key vault or orchestrator; AI keys stay on the NAS shim.
- App Store release (free Apple ID build only).
- Sending employer material to any outside AI.

## 5. Success assertion

> **WHEN** the founder scans, writes, signs or opens a file on his iPhone, **THE SYSTEM SHALL** give a clean result
> in one flow with each option saying in one line what it does, and **SHALL NOT** send a note marked Work (employer)
> off the NAS.

## Feedback ledger

- 2026-12-18: drag fix, trained corner model, auto filter and mode labels shipped on `claude/nas-web` (fa715da, 38d4ba4).
