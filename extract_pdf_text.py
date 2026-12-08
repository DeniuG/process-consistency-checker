#!/usr/bin/env python3
"""Optional local PDF text extraction via installed Poppler pdftotext; no OCR or upload."""
import argparse,shutil,subprocess,sys,tempfile
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('pdf',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 try:
  exe=shutil.which('pdftotext')
  if not exe:raise ValueError('Install Poppler pdftotext and add it to PATH')
  if a.pdf.stat().st_size>20_000_000:raise ValueError('PDF exceeds 20 MB')
  if a.pdf.resolve()==a.output.resolve():raise ValueError('Input and output must be different files')
  if a.output.exists():raise ValueError('Output exists; choose a different path')
  with tempfile.TemporaryDirectory() as t:
   tmp=Path(t)/'output.txt';subprocess.run([exe,'-enc','UTF-8','-layout',str(a.pdf.resolve()),str(tmp)],check=True,timeout=60,capture_output=True)
   if tmp.stat().st_size>2_000_000:raise ValueError('Extracted text exceeds 2 MB')
   text=tmp.read_text(encoding='utf-8');
   if not text.strip():raise ValueError('No extractable text; scanned PDFs require OCR separately')
   with a.output.open('x',encoding='utf-8') as f:f.write(text)
  return 0
 except Exception as e:print(str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
