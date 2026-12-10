"""Company database contract: one way in, labels a model may only propose, derived ontology.

DMS is the store (DR-0004). This is the contract every backend files against.
"""

from __future__ import annotations

import netie._scripts  # noqa: F401

from estate_ontology import (
    AUTO_APPLY,
    SENSITIVITY,
    EstateRefused,
    connect,
    connected,
    decide_labels,
    derive,
    ingest_document,
)

__all__ = (
    "AUTO_APPLY",
    "SENSITIVITY",
    "EstateRefused",
    "connect",
    "connected",
    "decide_labels",
    "derive",
    "ingest_document",
)
