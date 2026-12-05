# site/

`index.html` is a single offline page (no external request). It is generated, not hand-edited:

    python site/build.py          # regenerate from results_margin/ and orphan/behavior.py
    python site/build.py --check  # fails if index.html is out of date

`template.html` holds the text and the two JavaScript demos (a port of `orphan.behavior`, checked at load against the Python fingerprint).
