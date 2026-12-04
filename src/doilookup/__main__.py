"""Allow ``python -m doilookup``."""

import sys

from .cli import main

sys.exit(main())
