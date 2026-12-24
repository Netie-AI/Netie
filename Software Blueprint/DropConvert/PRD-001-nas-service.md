# PRD-001 - DropConvert as a NAS service for the phone

**Product:** DropConvert
**Owner:** founder
**Status:** draft - sliced into one epic with 1 ticket
**Repos in scope:** `Netie-AI/DropConvert` (service), `jian-hong/claude-history` (NAS deploy and Home launcher entry)
**Created:** 2026-12-18 (MYT)

---

## 1. Press release

### Any file from the phone, converted by DropConvert on the NAS

**Problem (founder words, 18 Dec 2026):** the phone app should be a native DropConvert: every file can be opened,
converted and configured.

**Solution:** DropConvert runs as a container on the Unraid NAS (Linux, CPU), with the same output contract
(`docs/output-contract.md`). The phone app (Space PRD-002) sends a file and reads the Markdown and tables back.

## 2. Rules kept

- Bind rule unchanged: the service binds `127.0.0.1:8765` inside the NAS host network. Tailnet access is through the
  Netie Scan server or `tailscale serve`, never a non-loopback bind.
- Token check and Host-header check stay. No secrets in the repo.
- Heavy optional parts (Whisper, Qwen) are optional on the NAS; `--check` reports what is available.

## 3. Out of scope

- Public internet exposure.
- Changing the output contract (any change bumps `contract:` in the same PR).

## 4. Success assertion

> **WHEN** a file is sent from the phone, **THE SYSTEM SHALL** return the same Markdown the Windows install writes
> for that file, or name the missing optional part.

## Feedback ledger
