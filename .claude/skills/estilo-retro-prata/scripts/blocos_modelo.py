# MODELO de roteiro para uma retrospectiva nova. Copie para <projeto>/scripts/blocos.py e troque tudo.
# bl(id, numero da narracao, cor, batidas de refrao depois da fala, passagem de entrada, cenas, textos)
#   cor: azul luau dance help sunset olimp vigilia encontro algo atend batismo bairro intelli god ouro
#   passagem: queima ouro chicote obturador faixas iris play
# S(quando, cena, entrada): quando = segundos dentro da narracao | 'i' inicio do bloco | 'r0','r8' batidas do refrao
#   entrada: corta dir esq cima baixo diag circ abre longe giro play
# T(de, ate, 'PALAVRA FORTE', 'frase pequena', canto, tamanho): canto be bd b te td t c (o linha.py troca sozinho se cair em rosto)
# musica/blocos.json precisa de cada id: {"luau":{"bpm":143,"c":20.2}}  c = segundo do refrao dentro de musica/seg/<id>.wav
V=list(FT); embaralha(V); MIX=V[:42]; TODAS=V*3
bl('abertura',0,'azul',8,'queima',[
 S('i','Frase',linhas=[dict(x='2026',g=1,s=470,t='n0',modo='soca')]),S(1.2,'Corredor','longe',fotos=MIX[:16]),S(3.2,'Rolo','diag',fotos=MIX[:10]),
 S('r0','Parede','corta',fotos=TODAS,cor='azul')],
 [T(1.3,3.0,'QUALQUER','não foi um ano','c',230)])
bl('evento',1,'luau',12,'ouro',[
 S('i','Frase',cor='luau',linhas=[dict(x='NOME',g=1,s=300,t='n0')]),S(1.5,'Cheia','dir',foto=V[0]),S(3.2,'Rolo','diag',fotos=V[:5]),
 S('r0','Quadro','corta',foto=V[1],foco='50% 50%',inteira=1),S('r6','Trio','diag',fotos=V[2:5])],
 [T(1.6,3.0,'DESTAQUE','frase pequena','be',190)])
bl('final',2,'azul',16,'ouro',[
 S('i','Parede',fotos=TODAS,cor='azul',cols=9,rows=7),S('r0','Frase','corta',cor='ouro',linhas=[dict(x='ATÉ 2027',g=1,s=300,t='s3',ouro=1)])],
 [T(0,1.5,'UM ANO',None,'c',300)],fimr=20)
