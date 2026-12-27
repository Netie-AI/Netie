# Local estate gate. Same command as .github/workflows/docs-ci.yml.
# GitHub docs-ci on main is green. This is still the merge gate this agent runs.
.PHONY: ci compile drift rule-drift
compile:
	python3 -m compileall -q scripts netie
ci: compile
	python3 scripts/check_docs.py
	python3 scripts/bug_log.py check
# Network: re-hash every upstream license. Not part of ci, so an upstream outage cannot block a merge.
drift:
	python3 scripts/ecosystem.py drift
# Network: public remotes only. Report generated-rule drift. Never writes. Not part of ci.
rule-drift:
	python3 scripts/rule_drift.py
