class ApplicationError(Exception):
    """Base application exception."""


class EntityNotFoundError(ApplicationError):
    """Raised when required entities are missing."""


class ValidationError(ApplicationError):
    """Raised for domain/application validation failures."""


class ExternalServiceError(ApplicationError):
    """Raised when external providers fail."""
