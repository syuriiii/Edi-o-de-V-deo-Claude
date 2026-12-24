import re,subprocess,html
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
O=Path.home()/'projetos/retro-fju/oficial';B='https://www.universal.org/noticias/post/'
P={'megahelp1':B+'mega-help-2026-reune-mais-de-300-mil-pessoas/','megahelp2':B+'setembro-amarelo-valorizacao-da-vida-mega-help/','megahelp3':B+'mega-help-2026-confira-como-esta-sendo-o-evento-no-distrito-anhembi-em-sao-paulo','megahelp4':'https://www.sympla.com.br/evento/mega-help/3554318',
'megadance1':B+'mega-dance-musical-2026-reune-15-mil-jovens-em-sao-paulo/','megadance2':B+'mega-dance-musical-alcanca-100-mil-pessoas-e-prepara-etapa-no-ibirapuera','megadance3':B+'a-galera-jovem-vai-tomar-conta-do-ibirapuera/',
'sunset1':B+'fju-sunset-deve-reunir-cerca-de-10-mil-pessoas-no-parque-villa-lobos-em-sp','sunset2':B+'fju-sunset-reune-jovens-em-sao-paulo-com-musica-fe-e-orientacoes-para-a-vida-amorosa','sunset3':'https://www.parquevillalobos.net/fju-sunset-reunira-jovens-no-parque-villa-lobos-em-sp/',
'luau1':B+'luau-fju-ondas-eternas-deve-reunir-mais-de-180-mil-jovens-pelo-mundo-em-megaevento-gratuito/','luau2':B+'luau-fju-ondas-eternas-reune-milhares-de-jovens/','luau3':'https://circuitomt.com.br/luau-ondas-eternas-deve-reunir-cerca-de-5-mil-jovens-na-orla-do-porto-neste-domingo/',
'olimp1':B+'em-sao-paulo-olimpiadas-fju-reunem-mais-de-7-mil-pessoas','olimp2':B+'olimpiadas-fju-reunem-mais-de-9-mil-atletas-em-todo-o-brasil/','olimp3':B+'olimpiadas-fju-reune-mais-de-7-mil-pessoas-em-sao-paulo'}
def c(u,o=None):
    a=['curl','-sL','--max-time','25','-w','%{http_code}',u]+(['-o',str(o)] if o else [])
    return subprocess.run(a,capture_output=True).stdout
def f(kv):
    k,u=kv; h=c(u).decode('utf8','ignore'); code=h[-3:]; h=html.unescape(h).replace('\\/','/')
    us=[]
    for m in re.findall(r'(?:content|src|data-src|href)="(https?://[^"]+?\.(?:jpe?g|png|webp)[^"]*)"',h)+[x for x in re.findall(r'https?://[^\s"\'<>)\\]+?\.(?:jpe?g|png|webp)',h)]:
        b=re.sub(r'-\d+x\d+(?=\.\w+$)','',m)
        if b not in us and not re.search('logo|icon|avatar|gravatar|sprite|banner-',b,re.I): us.append(b)
    out=[]
    for i,m in enumerate(us[:9]):
        p=O/f'{k}_{i}.img'; c(m,p); out.append((p.name,p.stat().st_size if p.exists() else 0,m[-70:]))
    return k,code,len(us),out
with ThreadPoolExecutor(8) as ex:
    for k,code,n,o in ex.map(f,P.items()):
        print(k,code,n); [print('   ',*x) for x in o]
