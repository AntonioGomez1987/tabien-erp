"""Excepciones de aplicación que pueden traducirse a respuestas HTTP."""


class RecursoNoEncontradoError(Exception):
    """El registro solicitado no existe."""


class ConflictoError(ValueError):
    """La operación entra en conflicto con datos o historial existentes."""
