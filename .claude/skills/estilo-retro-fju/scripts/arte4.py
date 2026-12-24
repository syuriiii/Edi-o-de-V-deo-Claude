import re
s=open('../../scripts/arte2.py').read()
i=s.index("P={");j=s.index("\ndef c(")
s=s[:i]+"""P={'enc1':B+'encontro-jovem-no-esconderijo-do-altissimo/','enc2':B+'desperta-jovem-uma-manha-para-a-juventude/','enc3':B+'convite-especial-participe-do-encontro-jovens-em-familia-neste-final-de-semana/','enc4':B+'em-producao-o-ide-tambem-e-uma-missao-para-a-juventude/'}"""+s[j:]
s=s.replace("logo|icon","favicon|icon|flags|logo-universal|profile").replace("of2.jpg","lixo.jpg")
exec(s)
