q=$1; shift; echo "$@" | tr ' ' '\n' | xargs -P4 -I{} sh -c "python3 estilos.py {} $q 2>&1 | tail -4 | sed 's/^/[{}] /'"
