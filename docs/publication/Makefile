.PHONY: download convert tei md clean

# Download PDFs
download:
	uv run 00_download_pdf.py

# Full pipeline: 01-pdf/*.pdf -> 02-tei/*.tei.xml -> 03-md/*.md
convert: tei md

# 01-pdf/*.pdf -> 02-tei/*.tei.xml (starts a disposable GROBID container)
tei:
	./01_pdf_tei.sh

# 02-tei/*.tei.xml -> 03-md/*.md
md:
	uv run 02_tei_md.py

clean:
	rm -f 02-tei/*.tei.xml 03-md/*.md
