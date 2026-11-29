#!/bin/sh
# Natural Maker-Breaker games: classical (Breaker first every turn) against stotting.
B="$(dirname "$0")/target/release/stott"
for g in span:4 span:5 span:6 tri:5 tri:6 tri:7 c4:5 c4:6 c4:7 pm:4 pm:6 ham:5 ham:6 ham:7 \
         ttt:3:3:3 ttt:3:4:3 ttt:4:4:3 ttt:4:4:4; do
  "$B" $g classic stotting makerfirst
done
