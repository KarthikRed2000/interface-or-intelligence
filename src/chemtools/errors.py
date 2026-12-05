"""Exceptions raised by chemtools. Every message says what to do next."""


class ChemToolsError(ValueError):
    """Base class for all chemtools errors."""


class InvalidSmilesError(ChemToolsError):
    """The SMILES string could not be parsed into a valid molecule."""


class InvalidSmartsError(ChemToolsError):
    """The SMARTS pattern could not be parsed."""


class InvalidReactionError(ChemToolsError):
    """The reaction SMARTS is invalid or does not match the reactants."""


class EmbeddingError(ChemToolsError):
    """3D coordinate generation failed."""
