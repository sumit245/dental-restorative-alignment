"""Domain exceptions."""


class DentReconError(Exception):
    """Base class for all domain errors."""


class CorruptInputError(DentReconError):
    """Input file cannot be parsed or is empty (SRS FR-AQ-003, Failure Type A)."""


class UnsupportedFormatError(DentReconError):
    """Input format is outside the supported set (SRS FR-AQ-001/002)."""


class ReleaseBlockedError(DentReconError):
    """Manufacturing release refused because a mandatory gate or approval is missing (CSR-007)."""
