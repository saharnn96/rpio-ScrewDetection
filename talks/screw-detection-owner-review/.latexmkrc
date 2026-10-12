$pdflatex = 'lualatex -synctex=1 %O %S';
$pdf_mode = 1;
@default_files = ('talk.tex');
system('python3', 'prepare_deck.py') == 0
  or die "Owner-review source or completeness check failed\n";
