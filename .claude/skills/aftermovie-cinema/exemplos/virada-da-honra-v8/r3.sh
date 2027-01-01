cd /root/projetos/noite-da-honra/rm; rm -f ../v8/r_*.mp4 ../v8/r3.log
# dois por vez; 264-1535 (a casa e a pregacao) e 2411-4252 (tunel ate a logo). A historia e a abertura vem prontas da v7
printf '%s\n' "264 680" "681 1100" "1101 1535" "2411 2747" "2748 3160" "3161 3560" "3561 3900" "3901 4252" | xargs -P 2 -L1 sh -c 'node video8.mjs $0 $1 ../v8/r_$0.mp4 2>&1 | grep "FIM\|rror" >> ../v8/r3.log'
echo TUDO >> ../v8/r3.log
