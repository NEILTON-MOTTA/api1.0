
from database.conexao import get_conexao, release_conexao,get_conexao_imagem, release_conexao_imagem


def buscar_quantidade_produto(codigo: str):
    conn = get_conexao()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT est_qtde
            FROM estoque
            WHERE est_codigo = %s
        """, (codigo,))

        resultado = cursor.fetchone()

        if resultado is None:
            return None

        return resultado[0]

    finally:
        cursor.close()
        release_conexao(conn)


def buscar_quantidade_fotos(codigo: str):
    conn = get_conexao_imagem()
    cursor = conn.cursor()

    try:
       cursor.execute("""
          SELECT count(fot_numero)  as xtot
          from fotos_produtos
          WHERE fot_codproduto = %s
       """, (codigo,))

       resultado = cursor.fetchone()

       if resultado is None:
           return None

       return resultado[0]

    finally:
        cursor.close()
        release_conexao_imagem(conn)


#-----------------------------------------------------------
# conta Produtos por descricao
#-----------------------------------------------------------
def contar_produtos_por_descricao(descricao: str):
    conn = get_conexao()
    cursor = conn.cursor()

    try:
       cursor.execute("""
         SELECT COUNT(*)
         FROM estoque
         WHERE est_descricao ILIKE %s
       """, (f"{descricao}%",))

       resultado = cursor.fetchone()

       if resultado is None:
           return None

       return resultado[0]

    finally:
        cursor.close()
        release_conexao(conn)

# -----------------------------------------------------------
# Conta produtos utilizando a conexão existente
# -----------------------------------------------------------
def contar_produtos(conn, descricao_produto):

    filtro, parametros = montar_filtro_produtos(descricao_produto)

    sql = f"""
        SELECT COUNT(*)
        FROM estoque
        LEFT JOIN fabricante
            ON fabricante.fab_codigo = estoque.est_fabricante
        WHERE {filtro}
    """

    with conn.cursor() as cursor:
        cursor.execute(sql, parametros)

        resultado = cursor.fetchone()
        return resultado[0] if resultado else 0

# -----------------------------------------------------------
# cria sql pesquisa estoque
# -----------------------------------------------------------
def montar_filtro_produtos(descricao_produto):
    palavras = descricao_produto.strip().split()

    if not palavras:
        return "", []

    # Primeira palavra: somente descrição
    condicoes = ["estoque.est_descricao ILIKE %s"]
    parametros = [f"{palavras[0]}%"]

    # Demais palavras: descrição, aplicação ou fabricante
    for palavra in palavras[1:]:
        condicoes.append("""
            (
                estoque.est_descricao ILIKE %s
                OR estoque.est_aplicacao ILIKE %s
                OR fabricante.fab_fabricante ILIKE %s
            )
        """)

        termo = f"%{palavra}%"
        parametros.extend([termo, termo, termo])

    return " AND ".join(condicoes), parametros
