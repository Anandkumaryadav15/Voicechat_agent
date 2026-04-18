import logging
import sys
from .config import settings

def setup_logger():
    # Basic logging setup
    logger = logging.getLogger("voicebot")
    logger.setLevel(settings.log_level.upper())
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        # Detailed formatter suitable for ELK / structured logging later
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
    return logger

logger = setup_logger()

# Optional: Opentelemetry setup could go here.
def setup_telemetry(app):
    pass
