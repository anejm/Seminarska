#!/bin/sh
cd `dirname $0`
for c in MMC Random RoundRobin ShortestQueue BestOfTwo Warmup; do
    opp_runall -j8 ./run -u Cmdenv -c $c
done
