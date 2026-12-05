"""metrics/ — OWNER: Person C. Delivery metrics in plain Python (no LLM).

Exports the real or fake implementation depending on config.USE_FAKES["metrics"].
"""

import config

if config.USE_FAKES["metrics"]:
    from metrics.fakes import delivery_metrics
else:
    from metrics.delivery import delivery_metrics

__all__ = ["delivery_metrics"]
