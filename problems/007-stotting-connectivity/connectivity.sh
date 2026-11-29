#!/bin/sh
# Lehman's connectivity game (winning sets = spanning trees) on small graphs: classical vs
# stotting. "tight" = the union of two edge-disjoint spanning trees (hence exactly 2(n-1) edges).
B="$(dirname "$0")/target/release/stott"
run() { printf '%s: ' "$1"; "$B" "$2" classic stotting lastswitch; }
run "K4 (tight)" spang:0-1.0-2.0-3.1-2.1-3.2-3
run "wheel W4 (tight)" spang:0-1.0-2.0-3.0-4.1-2.2-3.3-4.1-4
run "wheel W5 (tight)" spang:0-1.0-2.0-3.0-4.0-5.1-2.2-3.3-4.4-5.1-5
run "wheel W6 (tight)" spang:0-1.0-2.0-3.0-4.0-5.0-6.1-2.2-3.3-4.4-5.5-6.1-6
run "K5 minus 2 disjoint edges (tight)" spang:0-2.0-3.0-4.1-2.1-3.1-4.2-4.3-4
run "K5 minus a 2-edge path (tight)" spang:0-2.0-3.0-4.1-3.1-4.2-3.2-4.3-4
run "K3,4 (tight)" spang:0-3.0-4.0-5.0-6.1-3.1-4.1-5.1-6.2-3.2-4.2-5.2-6
run "K5 minus an edge (1 spare edge)" spang:0-2.0-3.0-4.1-2.1-3.1-4.2-3.2-4.3-4
run "octahedron K2,2,2 (2 spare edges)" spang:0-2.0-3.0-4.0-5.1-2.1-3.1-4.1-5.2-4.2-5.3-4.3-5
run "prism C3xK2 (9 edges, too few)" spang:0-1.1-2.0-2.3-4.4-5.3-5.0-3.1-4.2-5
