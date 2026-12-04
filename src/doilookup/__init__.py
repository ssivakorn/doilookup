"""Look up a paper's DOI from an author's last name and the title, via Crossref."""

__version__ = "0.0.1"

from .core import lookup  # noqa: E402

__all__ = ["lookup", "__version__"]
