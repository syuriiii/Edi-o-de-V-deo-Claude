cd /root/projetos/noite-da-honra/rm; : > ../v9/rend10.log
um(){ T=$(mktemp -d /tmp/rmv9.XXXXXX); TMPDIR=$T node video9.mjs $1 $2 ../v9/r_$1.mp4 2>&1 | grep "FIM\|rror" | cut -c1-160 >> ../v9/rend10.log; case "$T" in /tmp/rmv9.??????) rm -rf "$T";; esac; }
export -f um
printf '%s\n' "1101 1551" "0 263" "264 680" "681 1100" "2411 2747" "2748 3160" "3161 3560" "3561 3900" "3901 4054" "4055 4380" "4381 4709" "4710 4907" | xargs -P 2 -L1 bash -c 'um $0 $1'
echo TUDO >> ../v9/rend10.log
