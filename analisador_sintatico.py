import textwrap
from analisador_lexico import AnalisadorLexico, ler_arquivo


# Converte os tokens para os símbolos da gramática
def converter_tokens(tokens):
    entrada = []

    for token in tokens:
        tipo = token["tipo"]
        lexema = token["lexema"]

        if tipo == "IDENTIFICADOR":
            entrada.append("id")
        elif tipo in ("INTEIRO", "REAL"):
            entrada.append("num")
        elif tipo == "ERROR":
            entrada.append("ERRO_LEXICO")
        else:
            entrada.append(lexema)

    entrada.append("$")
    return entrada


# Conjuntos FIRST da gramática
FIRST = {
    "PROG": {"public"},
    "CMDS": {"int", "float", "char", "id", "if", "ε"},
    "CMD": {"int", "float", "char", "id", "if"},
    "DECL": {"int", "float", "char"},
    "TIPO": {"int", "float", "char"},
    "ATRIB": {"id"},
    "IF_STMT": {"if"},
    "SENAO": {"else", "ε"},
    "COND": {"(", "id", "num"},
    "OP_REL": {"==", "!=", "<", ">"},
    "E": {"(", "id", "num"},
    "E'": {"+", "-", "ε"},
    "T": {"(", "id", "num"},
    "T'": {"*", "/", "ε"},
    "F": {"(", "id", "num"}
}


# Conjuntos FOLLOW da gramática
FOLLOW = {
    "PROG": {"$"},
    "CMDS": {"}"},
    "CMD": {"int", "float", "char", "id", "if", "}"},
    "DECL": {"int", "float", "char", "id", "if", "}"},
    "TIPO": {"id"},
    "ATRIB": {"int", "float", "char", "id", "if", "}"},
    "IF_STMT": {"int", "float", "char", "id", "if", "}"},
    "SENAO": {"int", "float", "char", "id", "if", "}"},
    "COND": {")"},
    "OP_REL": {"(", "id", "num"},
    "E": {"==", "!=", "<", ">", ")", ";"},
    "E'": {"==", "!=", "<", ">", ")", ";"},
    "T": {"+", "-", "==", "!=", "<", ">", ")", ";"},
    "T'": {"+", "-", "==", "!=", "<", ">", ")", ";"},
    "F": {"*", "/", "+", "-", "==", "!=", "<", ">", ")", ";"}
}


# Tabela de análise preditiva LL(1)
TABELA = {}


def adicionar_regra(nao_terminal, producao, terminais):
    for terminal in terminais:
        TABELA[(nao_terminal, terminal)] = producao


# PROG
adicionar_regra(
    "PROG",
    ["public", "class", "id", "{", "public", "static",
     "void", "id", "(", ")", "{", "CMDS", "}", "}"],
    ["public"]
)

# CMDS
adicionar_regra("CMDS", ["CMD", "CMDS"],
                ["int", "float", "char", "id", "if"])
adicionar_regra("CMDS", ["ε"], ["}"])

# CMD
adicionar_regra("CMD", ["DECL"], ["int", "float", "char"])
adicionar_regra("CMD", ["ATRIB"], ["id"])
adicionar_regra("CMD", ["IF_STMT"], ["if"])

# DECL
adicionar_regra("DECL", ["TIPO", "id", ";"],
                ["int", "float", "char"])

# TIPO
adicionar_regra("TIPO", ["int"], ["int"])
adicionar_regra("TIPO", ["float"], ["float"])
adicionar_regra("TIPO", ["char"], ["char"])

# ATRIB
adicionar_regra("ATRIB", ["id", "=", "E", ";"], ["id"])

# IF_STMT
adicionar_regra(
    "IF_STMT",
    ["if", "(", "COND", ")", "{", "CMDS", "}", "SENAO"],
    ["if"]
)

# SENAO
adicionar_regra("SENAO", ["else", "{", "CMDS", "}"], ["else"])
adicionar_regra("SENAO", ["ε"],
                ["int", "float", "char", "id", "if", "}"])

# COND
adicionar_regra("COND", ["E", "OP_REL", "E"], ["(", "id", "num"])

# OP_REL
adicionar_regra("OP_REL", ["=="], ["=="])
adicionar_regra("OP_REL", ["!="], ["!="])
adicionar_regra("OP_REL", ["<"], ["<"])
adicionar_regra("OP_REL", [">"], [">"])

# E
adicionar_regra("E", ["T", "E'"], ["(", "id", "num"])

# E'
adicionar_regra("E'", ["+", "T", "E'"], ["+"])
adicionar_regra("E'", ["-", "T", "E'"], ["-"])
adicionar_regra("E'", ["ε"], ["==", "!=", "<", ">", ")", ";"])

# T
adicionar_regra("T", ["F", "T'"], ["(", "id", "num"])

# T'
adicionar_regra("T'", ["*", "F", "T'"], ["*"])
adicionar_regra("T'", ["/", "F", "T'"], ["/"])
adicionar_regra("T'", ["ε"],
                ["+", "-", "==", "!=", "<", ">", ")", ";"])

# F
adicionar_regra("F", ["(", "E", ")"], ["("])
adicionar_regra("F", ["id"], ["id"])
adicionar_regra("F", ["num"], ["num"])


def mostrar_tabela():
    print("\nTABELA DE ANÁLISE PREDITIVA LL(1)")
    print("-" * 60)

    for (nao_terminal, terminal), producao in TABELA.items():
        lado_direito = " ".join(producao)
        print(f"M[{nao_terminal}, {terminal}] = "
              f"{nao_terminal} -> {lado_direito}")


# Exibe os conjuntos FOLLOW
def mostrar_follow():
    print("\nCONJUNTOS FOLLOW")
    print("-" * 50)

    for nao_terminal, conjunto in FOLLOW.items():
        elementos = ", ".join(sorted(conjunto))
        print(f"FOLLOW({nao_terminal}) = {{ {elementos} }}")


# Exibe os conjuntos FIRST
def mostrar_first():
    print("\nCONJUNTOS FIRST")
    print("-" * 50)

    for nao_terminal, conjunto in FIRST.items():
        elementos = ", ".join(sorted(conjunto))
        print(f"FIRST({nao_terminal}) = {{ {elementos} }}")


# Integra o analisador léxico com o sintático
def testar_integracao(nome_arquivo):
    codigo = ler_arquivo(nome_arquivo)

    lexico = AnalisadorLexico(codigo)
    tokens = lexico.analisar()

    erros = [token for token in tokens if token["tipo"] == "ERROR"]

    if erros:
        print("Foram encontrados erros léxicos:")
        for erro in erros:
            print(erro)
        return

    print("\nTOKENS RECEBIDOS DO ANALISADOR LÉXICO")
    print("-" * 50)

    for token in tokens:
        print(
            f"Tipo: {token['tipo']:<25} "
            f"Lexema: {token['lexema']}"
        )

    entrada = converter_tokens(tokens)

    print("\nENTRADA DO ANALISADOR SINTÁTICO")
    print("-" * 50)
    print(" ".join(entrada))

    return entrada


# Realiza a análise sintática preditiva usando pilha
def analisar_sintaticamente(entrada):
    pilha = ["$", "PROG"]
    posicao = 0
    passo = 1

    # Mostra cada informação em uma linha separada.
    # Se o texto for longo, continua na linha seguinte com recuo.
    def exibir_campo(rotulo, conteudo, largura=100):
        texto = str(conteudo)
        largura_texto = largura - len(rotulo) - 2

        linhas = textwrap.wrap(
            texto,
            width=largura_texto,
            break_long_words=False,
            break_on_hyphens=False
        ) or [""]

        print(f"{rotulo}: {linhas[0]}")
        for linha in linhas[1:]:
            print(" " * (len(rotulo) + 2) + linha)

    def exibir_passo(numero, pilha_atual, entrada_atual, acao):
        print(f"\nPASSO: {numero}")
        exibir_campo("PILHA", pilha_atual)
        exibir_campo("ENTRADA", entrada_atual)
        exibir_campo("AÇÃO", acao)
        print("-" * 100)

    print("\nANÁLISE SINTÁTICA")
    print("=" * 100)

    while pilha:
        # Evita acessar uma posição inexistente da entrada
        if posicao >= len(entrada):
            print("\nERRO: fim inesperado da entrada.")
            print("Programa com erro sintático!")
            return False

        topo = pilha[-1]
        atual = entrada[posicao]

        pilha_texto = " ".join(pilha)
        entrada_texto = " ".join(entrada[posicao:])

        # Caso 1: pilha e entrada chegaram ao fim
        if topo == "$" and atual == "$":
            exibir_passo(passo, pilha_texto, entrada_texto, "ACEITA")
            print("\nPrograma sintaticamente correto!")
            return True

        # Caso 2: topo é um terminal
        if topo not in FIRST:
            if topo == atual:
                pilha.pop()
                posicao += 1
                acao = f"Consome '{atual}'"
            else:
                acao = (
                    f"ERRO: esperado '{topo}', "
                    f"encontrado '{atual}'"
                )
                exibir_passo(passo, pilha_texto, entrada_texto, acao)
                print("\nPrograma com erro sintático!")
                return False

        # Caso 3: topo é um não terminal
        else:
            producao = TABELA.get((topo, atual))

            if producao is None:
                esperados = sorted(
                  terminal
                  for (nao_terminal, terminal) in TABELA
                  if nao_terminal == topo
    )

                acao = (
                     f"ERRO: encontrado '{atual}'. "
                     f"Esperado um destes símbolos: {', '.join(esperados)}. "
                     f"Regra M[{topo}, {atual}] não definida."
    )

                exibir_passo(passo, pilha_texto, entrada_texto, acao)
                print("\nPrograma com erro sintático!")
                return False

            pilha.pop()

            if producao != ["ε"]:
                for simbolo in reversed(producao):
                    pilha.append(simbolo)

            acao = f"{topo} -> {' '.join(producao)}"

        exibir_passo(passo, pilha_texto, entrada_texto, acao)
        passo += 1

    return False


if __name__ == "__main__":
    entrada = testar_integracao("exemplo_sintatico_valido.java")

    mostrar_first()
    mostrar_follow()
    mostrar_tabela()

    if entrada is not None:
        analisar_sintaticamente(entrada)
