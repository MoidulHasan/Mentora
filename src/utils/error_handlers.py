"""
Error handling utilities and custom exceptions
"""
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TutoringError(Exception):
    """Base exception for tutoring-related errors"""
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class StudentNotFoundError(TutoringError):
    """Raised when a student is not found"""
    pass


class SessionNotFoundError(TutoringError):
    """Raised when a session is not found"""
    pass


class SessionInactiveError(TutoringError):
    """Raised when trying to interact with an inactive session"""
    pass


class LLMError(TutoringError):
    """Raised when LLM API call fails"""
    pass


class ValidationError(TutoringError):
    """Raised when input validation fails"""
    pass


class RateLimitError(TutoringError):
    """Raised when API rate limit is exceeded"""
    pass


def handle_llm_error(func):
    """Decorator to handle LLM-related errors with retry logic"""
    import asyncio
    from functools import wraps

    @wraps(func)
    async def wrapper(*args, **kwargs):
        max_retries = 3
        retry_delay = 1  # seconds

        for attempt in range(max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                error_msg = str(e).lower()

                # Check for rate limit errors
                if "rate" in error_msg or "quota" in error_msg:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                        logger.warning(f"Rate limit hit, retrying in {wait_time}s...")
                        await asyncio.sleep(wait_time)
                        continue
                    else:
                        raise RateLimitError(
                            "API rate limit exceeded. Please try again later.",
                            {"original_error": str(e)}
                        )

                # Check for timeout errors
                elif "timeout" in error_msg:
                    if attempt < max_retries - 1:
                        logger.warning(f"Request timeout, retrying (attempt {attempt + 1}/{max_retries})...")
                        await asyncio.sleep(retry_delay)
                        continue
                    else:
                        raise LLMError(
                            "Request timed out after multiple attempts.",
                            {"original_error": str(e)}
                        )

                # Check for authentication errors
                elif "auth" in error_msg or "api key" in error_msg:
                    raise LLMError(
                        "Authentication failed. Please check your API key.",
                        {"original_error": str(e)}
                    )

                # Other errors
                else:
                    if attempt < max_retries - 1:
                        logger.warning(f"LLM error, retrying (attempt {attempt + 1}/{max_retries})...")
                        await asyncio.sleep(retry_delay)
                        continue
                    else:
                        raise LLMError(
                            f"Failed to get response from LLM: {str(e)}",
                            {"original_error": str(e)}
                        )

    return wrapper


def validate_message_length(message: str, max_length: int = 1000) -> str:
    """Validate and truncate message length"""
    if not message or not message.strip():
        raise ValidationError("Message cannot be empty")

    if len(message) > max_length:
        logger.warning(f"Message truncated from {len(message)} to {max_length} characters")
        return message[:max_length]

    return message


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks"""
    # Remove potentially dangerous characters
    # This is a simple example - in production, use a proper sanitization library
    import re

    # Remove control characters except newlines and tabs
    sanitized = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)

    return sanitized.strip()
