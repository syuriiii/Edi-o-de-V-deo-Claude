import re
s=open('../../scripts/arte2.py').read()
i=s.index("P={");j=s.index("\ndef c(")
s=s[:i]+"""P={'bat1':B+'batismo-nas-aguas-uma-decisao-por-uma-nova-vida/','bat2':B+'dia-31/12-das-17h-as-20h30-no-templo-de-salomao-o-batismo-nas-aguas-especial','bat3':B+'domingo-o-grande-batismo-nas-aguas/','bat4':B+'batismo-nas-aguas-em-preparacao-a-fogueira-santa-no-monte-siao','fj':'https://forcajovemuniversal.com/','fjpt':'https://www.igrejauniversal.pt/fju/','fjlu':'https://centredaccueil.lu/fju/','angra':'https://fjbangra.webnode.page/','tarde':B+'fju-tarde-da-juventude-reune-milhares-de-jovens-no-templo-de-salomao-sp'}"""+s[j:]
s=s.replace("logo|icon","favicon|icon").replace("s[:10]","s[:14]").replace("of2.jpg","of3.jpg")
exec(s)
