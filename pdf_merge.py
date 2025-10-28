#!/usr/bin/env python

from PyPDF2 import PdfMerger


# By appending in the end
def by_appending():
    merger = PdfMerger()
    # Either provide file stream
    f1 = open("pdf01.pdf", "rb")
    merger.append(f1)
    # Or direct file path
    merger.append("pdf02.pdf")

    merger.write("mergedPdf.pdf")


# By inserting at after an specified page no.
def by_inserting():
    merger = PdfMerger()
    merger.append("pdf01.pdf")
    merger.merge(0, "pdf02.pdf")
    merger.write("mergedsucc.pdf")


if __name__ == "__main__":
    by_appending()
    by_inserting()