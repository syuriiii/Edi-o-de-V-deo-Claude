r(){ for w in 0 1 2 3; do SUB=$2 node render.mjs $1 v $w/4 & done; wait; }
r tipo 4; r hipno 3; r xerox 2
