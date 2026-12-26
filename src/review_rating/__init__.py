"""Predict 1 to 5 stars from the text of a Portuguese review, with an honest test.

What it does: holds the package; the modules are read in the order of the picture.
Who calls it: the tasks in tasks.py, the tests and tools/build_docs.py.
What it returns: nothing on import, so importing costs no time.

    records -> words -> split -> generator, public -> models -> metrics -> study -> app
                                                         |
                                                         +-> language_model (optional) -> measure
"""
