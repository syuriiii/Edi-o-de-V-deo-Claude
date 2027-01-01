cd /root/projetos/noite-da-honra/rm; rm -f ../v9/rend.log
printf '%s\n' "4710 4907" "3901 4054" "0 263" "4055 4380" "4381 4709" "264 680" "681 1100" "1101 1535" "2411 2747" "2748 3160" "3161 3560" "3561 3900" | xargs -P 2 -L1 sh -c 'node video9.mjs $0 $1 ../v9/r_$0.mp4 2>&1 | grep "FIM\|rror" >> ../v9/rend.log'
echo TUDO >> ../v9/rend.log; bash ../v9/fim.sh
