$pdflatex='lualatex -synctex=1 --shell-escape %O %S';
$pdf_mode = 1;
@default_files = ('talk.tex');
# Lua reads chart data outside TeX's recorder; redraw on each build invocation.
$go_mode = 3;

# Prepare counts and chart data; chartgen draws during the TeX run.
my $checkout_python = '../../.local-design/evaluation-diagrams-venv/bin/python';
my $chart_python = $ENV{'CHARTGEN_PYTHON'} // (-x $checkout_python ? $checkout_python : 'python3');
# Use the label-wrapping renderer also used by the SEAMS paper on au-laptop.
# It includes the statistical charts and heatmap cell-text fixes (PLOTTING.md).
my $chart_module = $ENV{'CHARTGEN_MODULE'} // "$ENV{'HOME'}/worktrees/chartgen-label-wrap-f22c500/target/release/libchartgen_luatex.so";
my $chart_provenance = $ENV{'CHARTGEN_PROVENANCE'} // 'renderer/label-wrap-build.json';
system($chart_python, 'prepare_chartgen.py', '--module', $chart_module,
       '--renderer-provenance', $chart_provenance) == 0
  or die "Could not prepare chart data; check CHARTGEN_PYTHON, CHARTGEN_MODULE and CHARTGEN_PROVENANCE\n";
system('python3', 'prepare_campaign.py') == 0
  or die "Could not verify and prepare current-property campaign results\n";
system('python3', 'write_latency.py') == 0
  or die "Could not derive verified primary latency results\n";
system('python3', 'write_ablation_v4.py') == 0
  or die "Could not derive RQ3 values from the verified consistency-study counts\n";
system('python3', '../tools/check_listings.py', 'tc-v4-frames.tex', '--source-root', 'sources/listing-snapshot') == 0
  or die "Presentation listing differs from its pinned source\n";
