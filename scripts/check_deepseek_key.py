"""Check DeepSeek API key validity without exposing the full key.

This script reads `DEEPSEEK_API_KEY` from `config.py` (which loads `.env`),
then calls `https://api.deepseek.com/v1/models` with the key and reports
the HTTP status and a short, masked summary. It never prints the full key.
"""
import sys
import logging
import requests
from config import DEEPSEEK_API_KEY

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("check_deepseek_key")


def mask_key(k: str) -> str:
    if not k:
        return "<none>"
    if len(k) <= 8:
        return k[0] + "..." + k[-1]
    return f"{k[:4]}...{k[-4:]}"


def main():
    logger.info("Starting DeepSeek API key check")

    if not DEEPSEEK_API_KEY:
        logger.error("DEEPSEEK_API_KEY not set. Please add it to your .env or environment.")
        sys.exit(2)

    masked = mask_key(DEEPSEEK_API_KEY)
    logger.info(f"DEEPSEEK_API_KEY present (masked): {masked}")

    url = "https://api.deepseek.com/v1/models"
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}

    try:
        resp = requests.get(url, headers=headers, timeout=10)
    except Exception as e:
        logger.error(f"Network error when contacting DeepSeek: {e}")
        sys.exit(3)

    logger.info(f"HTTP status: {resp.status_code}")

    if resp.status_code == 200:
        # Try to show how many models (non-sensitive)
        try:
            j = resp.json()
            # Depending on API, data may be in 'data' or top-level list
            count = None
            if isinstance(j, dict) and 'data' in j and isinstance(j['data'], list):
                count = len(j['data'])
            elif isinstance(j, list):
                count = len(j)
            logger.info(f"Key validated: API reachable and returned {count if count is not None else 'N'} models")
            sys.exit(0)
        except Exception:
            logger.info("Key validated: received 200 OK (response not JSON-parsable)")
            sys.exit(0)

    elif resp.status_code == 401:
        # Authentication failure
        logger.error("Authentication failed (401). The API rejected your key.")
        logger.error("Double-check the key in .env, ensure there are no surrounding quotes or whitespace.")
        logger.error("If newly created, allow a minute for activation. Contact DeepSeek support if issue persists.")
        # Try to surface server message without leaking key
        try:
            body = resp.json()
            msg = body.get('error', {}).get('message') if isinstance(body, dict) else None
            if msg:
                logger.error(f"Server message: {msg}")
        except Exception:
            pass
        sys.exit(4)
    else:
        logger.warning(f"Unexpected HTTP status from DeepSeek: {resp.status_code}")
        try:
            logger.debug(f"Response body: {resp.text}")
        except Exception:
            pass
        sys.exit(5)


if __name__ == '__main__':
    main()
