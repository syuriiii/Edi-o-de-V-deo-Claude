# q.sh nome colunas s1 s2 ... (segundos do video)
n=$1;c=$2;shift 2; f=$(python3 -c "import sys;print(','.join(str(round(float(x)*30)) for x in sys.argv[1:]))" "$@"); P=PROJETO_AQUI ESC=${ESC:-.5} bash PROJETO_AQUI/scripts/st.sh $n $c $f
