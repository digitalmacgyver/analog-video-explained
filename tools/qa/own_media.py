"""A pytest plugin that gives one run of the tests a Manim cache of its own.

Runs side by side that share ./media/ take each other's files away, and dozens of tests then fail that
have nothing wrong with them. Start each run with its own folder:

    OWN_MEDIA=/tmp/media1 PYTHONPATH=tools/qa ./venv/bin/python -m pytest -p own_media --basetemp /tmp/run1 tests/test_tape.py
"""
import os

from manim import config

config.media_dir = os.environ["OWN_MEDIA"]
