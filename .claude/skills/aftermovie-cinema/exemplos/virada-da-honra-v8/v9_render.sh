cd /root/projetos/noite-da-honra/rm; : > ../v9/rend2.log
um(){ T=$(mktemp -d /tmp/rmv9.XXXXXX); TMPDIR=$T node video9.mjs $1 $2 ../v9/r_$1.mp4 2>&1 | grep "FIM\|rror" | cut -c1-160 >> ../v9/rend2.log; case "$T" in /tmp/rmv9.??????) rm -rf "$T";; esac; }
export -f um
printf '%s\n' "681 1100" "1101 1535" "2411 2747" "2748 3160" "3161 3560" "3561 3900" | xargs -P 2 -L1 bash -c 'um $0 $1'
echo TUDO >> ../v9/rend2.log
for r in 0 264 681 1101 2411 2748 3161 3561 3901 4055 4381 4710; do [ -f ../v9/r_$r.mp4 ] || { echo "FALTA $r"; echo ACABOU; exit 1; }; done
bash ../v9/fim.sh
