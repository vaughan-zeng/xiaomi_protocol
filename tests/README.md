# HACS review regression tests

These tests exercise the ten items in [hacs/default #17097](https://github.com/hacs/default/pull/17097). They use Home Assistant's test fixtures and synthetic Xiaomi devices only; no real device tokens or LAN access are required.

On Python 3.14, in a dedicated virtual environment:

```sh
python -m pip install -r tests/requirements.txt
python -m pytest -q -o asyncio_mode=auto tests/test_hacs_review.py
```

The HACS and Hassfest validation workflows remain separate release checks.
