import os
import logging

LOG_DIR = os.path.dirname(os.path.realpath(__file__))
LOG_FILE = os.path.join(LOG_DIR, "agents.log")


logging.basicConfig(
    level=logging.DEBUG,
    filename=LOG_FILE,
    filemode='a',
    format='%(asctime)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)
