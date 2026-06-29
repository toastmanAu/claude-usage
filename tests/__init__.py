# Seed the FX-rate cache so the test suite never makes a network call for the
# USD->AUD conversion (get_dashboard_data / fmt_cost call fxrate.get_aud_rate).
# tests/test_fxrate.py resets this cache itself to exercise the real logic.
import time as _time

import fxrate as _fxrate

_fxrate._cache["rate"] = 1.5
_fxrate._cache["ts"] = _time.time()
