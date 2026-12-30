#!/bin/sh
set -eu
python prepare.py
python build.py
node test.js
node regression.js
python milp.py
python browser.py
python qa.py
