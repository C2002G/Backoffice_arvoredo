import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple

DB_NAME = "arvoredo.db"


def get_connection():
    """Retorna conexao com banco de dados."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_db():
    """Inicializa o banco de dados com todas as tabelas."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            quantidade_total INTEGER DEFAULT 0,
            valor_total REAL DEFAULT 0,
            data_criacao TEXT
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS produto_marcas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            codigo TEXT UNIQUE,
            marca TEXT NOT NULL,
            preco_unitario REAL NOT NULL,
            quantidade INTEGER DEFAULT 0,
            data_cadastro TEXT,
            data_validade TEXT,
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS historico_movimentacao (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_marca_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            data_hora TEXT,
            motivo TEXT,
            FOREIGN KEY (produto_marca_id) REFERENCES produto_marcas(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            apelido TEXT,
            cpf TEXT,
            fiando INTEGER DEFAULT 0,
            data_criacao TEXT
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            data_hora TEXT,
            status TEXT DEFAULT 'consumindo',
            total REAL DEFAULT 0,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS pedido_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            produto_marca_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            preco_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            observacao TEXT,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (produto_marca_id) REFERENCES produto_marcas(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS cozinha_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            data_cadastro TEXT
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS pedido_itens_cozinha (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            cozinha_item_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            preco_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            observacao TEXT,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (cozinha_item_id) REFERENCES cozinha_itens(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sangria_diaria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_referencia TEXT UNIQUE NOT NULL,
            saldo_inicial REAL NOT NULL DEFAULT 300,
            total_vendas REAL NOT NULL DEFAULT 0,
            total_sangria REAL NOT NULL DEFAULT 0,
            saldo_final REAL NOT NULL DEFAULT 300,
            atualizado_em TEXT
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sangria_movimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_referencia TEXT NOT NULL,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL,
            observacao TEXT,
            data_hora TEXT
        )
    """
    )

    try:
        cursor.execute("ALTER TABLE produto_marcas ADD COLUMN data_validade TEXT")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


def buscar_marca_por_produto_e_marca(produto_id: int, marca: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT * FROM produto_marcas
        WHERE produto_id = ? AND LOWER(marca) = LOWER(?)
        """,
        (produto_id, marca),
    )
    row = cursor.fetchone()
    conn.close()
    return row


# ===== PRODUTOS =====


def inserir_produto(nome: str, categoria: str) -> Tuple[bool, str, int]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO produtos (nome, categoria, data_criacao) VALUES (?, ?, ?)",
            (nome, categoria, datetime.now().strftime("%d/%m/%Y %H:%M")),
        )
        conn.commit()
        produto_id = cursor.lastrowid
        conn.close()
        return True, "Produto cadastrado!", produto_id
    except Exception as e:
        return False, f"Erro: {str(e)}", -1


def inserir_marca_produto(
    produto_id: int,
    codigo: str,
    marca: str,
    preco: float,
    quantidade: int = 0,
    data_validade: str = "",
) -> Tuple[bool, str, int]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO produto_marcas
               (produto_id, codigo, marca, preco_unitario, quantidade, data_cadastro, data_validade)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                produto_id,
                codigo,
                marca,
                preco,
                quantidade,
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                data_validade,
            ),
        )
        conn.commit()
        marca_id = cursor.lastrowid
        conn.close()
        return True, "Marca adicionada!", marca_id
    except sqlite3.IntegrityError:
        return False, "Codigo ja existe!", -1
    except Exception as e:
        return False, f"Erro: {str(e)}", -1


def listar_produtos() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT p.id, p.nome, p.categoria, p.data_criacao,
               COUNT(pm.id) AS total_marcas,
               SUM(pm.quantidade) AS quantidade_total,
               SUM(pm.quantidade * pm.preco_unitario) AS valor_total
        FROM produtos p
        LEFT JOIN produto_marcas pm ON p.id = pm.produto_id
        GROUP BY p.id
        ORDER BY p.nome
    """
    )
    produtos = cursor.fetchall()
    conn.close()
    return produtos


def listar_marcas_produto(produto_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT pm.id, pm.codigo, pm.marca, pm.preco_unitario, pm.quantidade, pm.data_cadastro, pm.data_validade
        FROM produto_marcas pm
        WHERE pm.produto_id = ?
        ORDER BY pm.marca
    """,
        (produto_id,),
    )
    marcas = cursor.fetchall()
    conn.close()
    return marcas


def obter_marca_por_id(marca_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produto_marcas WHERE id = ?", (marca_id,))
    marca = cursor.fetchone()
    conn.close()
    return marca


def atualizar_quantidade_marca(marca_id: int, nova_quantidade: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produto_marcas SET quantidade = ? WHERE id = ?",
            (nova_quantidade, marca_id),
        )
        conn.commit()
        conn.close()
        return True, "Quantidade atualizada!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def adicionar_estoque_marca(marca_id: int, quantidade: int) -> Tuple[bool, str]:
    """Soma quantidade ao estoque da marca."""
    try:
        marca = obter_marca_por_id(marca_id)
        if not marca:
            return False, "Marca nao encontrada"
        nova_quantidade = int(marca["quantidade"] or 0) + int(quantidade or 0)
        return atualizar_quantidade_marca(marca_id, nova_quantidade)
    except Exception as e:
        return False, f"Erro: {str(e)}"


def adicionar_historico(
    marca_id: int, tipo: str, quantidade: int, motivo: str = ""
) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO historico_movimentacao (produto_marca_id, tipo, quantidade, data_hora, motivo)
               VALUES (?, ?, ?, ?, ?)""",
            (
                marca_id,
                tipo,
                quantidade,
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                motivo,
            ),
        )
        conn.commit()
        conn.close()
        return True, "Historico registrado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def listar_historico_marca(marca_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM historico_movimentacao WHERE produto_marca_id = ? ORDER BY data_hora DESC",
        (marca_id,),
    )
    historico = cursor.fetchall()
    conn.close()
    return historico


def listar_registros_cadastro() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT hm.id,
               hm.quantidade,
               hm.data_hora,
               hm.tipo,
               hm.motivo,
               p.id AS produto_id,
               p.nome,
               p.categoria,
               pm.id AS marca_id,
               pm.marca,
               pm.preco_unitario,
               pm.data_validade
        FROM historico_movimentacao hm
        JOIN produto_marcas pm ON hm.produto_marca_id = pm.id
        JOIN produtos p ON pm.produto_id = p.id
        WHERE LOWER(hm.tipo) = 'entrada'
        ORDER BY hm.id DESC
    """
    )
    registros = cursor.fetchall()
    conn.close()
    return registros


def listar_historico_produto(produto_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT hm.id, hm.tipo, hm.quantidade, hm.data_hora, hm.motivo, pm.marca
        FROM historico_movimentacao hm
        JOIN produto_marcas pm ON hm.produto_marca_id = pm.id
        WHERE pm.produto_id = ?
        ORDER BY hm.id DESC
    """,
        (produto_id,),
    )
    historico = cursor.fetchall()
    conn.close()
    return historico


# ===== CLIENTES =====


def inserir_cliente(
    nome: str, apelido: str = "", cpf: str = "", fiando: bool = False
) -> Tuple[bool, str, int]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO clientes (nome, apelido, cpf, fiando, data_criacao)
               VALUES (?, ?, ?, ?, ?)""",
            (
                nome,
                apelido,
                cpf,
                1 if fiando else 0,
                datetime.now().strftime("%d/%m/%Y"),
            ),
        )
        conn.commit()
        cliente_id = cursor.lastrowid
        conn.close()
        return True, "Cliente cadastrado!", cliente_id
    except Exception as e:
        return False, f"Erro: {str(e)}", -1


def listar_clientes() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes ORDER BY nome")
    clientes = cursor.fetchall()
    conn.close()
    return clientes


def obter_cliente(cliente_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
    cliente = cursor.fetchone()
    conn.close()
    return dict(cliente) if cliente else None


# ===== PEDIDOS =====


def inserir_pedido(cliente_id: int, status: str = "consumindo") -> Tuple[bool, str, int]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pedidos (cliente_id, data_hora, status) VALUES (?, ?, ?)",
            (cliente_id, datetime.now().strftime("%d/%m/%Y %H:%M"), status),
        )
        conn.commit()
        pedido_id = cursor.lastrowid
        conn.close()
        return True, "Pedido criado!", pedido_id
    except Exception as e:
        return False, f"Erro: {str(e)}", -1


def adicionar_item_pedido(
    pedido_id: int,
    marca_id: int,
    quantidade: int,
    preco_unitario: float,
    observacao: str = "",
) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        subtotal = quantidade * preco_unitario
        cursor.execute(
            """INSERT INTO pedido_itens (pedido_id, produto_marca_id, quantidade, preco_unitario, subtotal, observacao)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (pedido_id, marca_id, quantidade, preco_unitario, subtotal, observacao),
        )
        conn.commit()
        conn.close()
        atualizar_total_pedido(pedido_id)
        return True, "Item adicionado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def adicionar_item_pedido_cozinha(
    pedido_id: int,
    cozinha_item_id: int,
    quantidade: int,
    preco_unitario: float,
    observacao: str = "",
) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        subtotal = quantidade * preco_unitario
        cursor.execute(
            """INSERT INTO pedido_itens_cozinha
               (pedido_id, cozinha_item_id, quantidade, preco_unitario, subtotal, observacao)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                pedido_id,
                cozinha_item_id,
                quantidade,
                preco_unitario,
                subtotal,
                observacao,
            ),
        )
        conn.commit()
        conn.close()
        atualizar_total_pedido(pedido_id)
        return True, "Item de cozinha adicionado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def listar_pedidos_cliente(cliente_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM pedidos WHERE cliente_id = ? ORDER BY data_hora DESC",
        (cliente_id,),
    )
    pedidos = cursor.fetchall()
    conn.close()
    return pedidos


def listar_pedidos() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT p.id, p.cliente_id, p.data_hora, p.status, p.total, c.nome AS cliente
        FROM pedidos p
        JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.id DESC
    """
    )
    pedidos = cursor.fetchall()
    conn.close()
    return pedidos


def atualizar_pedido(pedido_id: int, cliente_id: int, status: str) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE pedidos SET cliente_id = ?, status = ? WHERE id = ?",
            (cliente_id, status, pedido_id),
        )
        conn.commit()
        conn.close()
        return True, "Pedido atualizado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def atualizar_status_pedido(pedido_id: int, status: str) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (status, pedido_id),
        )
        conn.commit()
        conn.close()
        return True, "Status do pedido atualizado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def limpar_itens_pedido(pedido_id: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pedido_itens WHERE pedido_id = ?", (pedido_id,))
        cursor.execute("DELETE FROM pedido_itens_cozinha WHERE pedido_id = ?", (pedido_id,))
        conn.commit()
        conn.close()
        atualizar_total_pedido(pedido_id)
        return True, "Itens removidos!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def listar_itens_pedido(pedido_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT pi.*, pm.marca, p.nome
           FROM pedido_itens pi
           JOIN produto_marcas pm ON pi.produto_marca_id = pm.id
           JOIN produtos p ON pm.produto_id = p.id
           WHERE pi.pedido_id = ?""",
        (pedido_id,),
    )
    itens = cursor.fetchall()
    conn.close()
    return itens


def listar_itens_pedido_cozinha(pedido_id: int) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT pic.*, ci.nome
           FROM pedido_itens_cozinha pic
           JOIN cozinha_itens ci ON pic.cozinha_item_id = ci.id
           WHERE pic.pedido_id = ?""",
        (pedido_id,),
    )
    itens = cursor.fetchall()
    conn.close()
    return itens


def listar_itens_pedido_completo(pedido_id: int) -> List:
    itens = []
    for item in listar_itens_pedido(pedido_id):
        itens.append(
            {
                "tipo": "produto",
                "item_id": item["produto_marca_id"],
                "nome": f"{item['nome']} - {item['marca']}",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
                "subtotal": item["subtotal"],
                "observacao": item["observacao"] or "",
            }
        )

    for item in listar_itens_pedido_cozinha(pedido_id):
        itens.append(
            {
                "tipo": "cozinha",
                "item_id": item["cozinha_item_id"],
                "nome": item["nome"],
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
                "subtotal": item["subtotal"],
                "observacao": item["observacao"] or "",
            }
        )

    return itens


def atualizar_total_pedido(pedido_id: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(subtotal) FROM pedido_itens WHERE pedido_id = ?", (pedido_id,))
        total_produtos = cursor.fetchone()[0] or 0

        cursor.execute(
            "SELECT SUM(subtotal) FROM pedido_itens_cozinha WHERE pedido_id = ?",
            (pedido_id,),
        )
        total_cozinha = cursor.fetchone()[0] or 0

        cursor.execute(
            "UPDATE pedidos SET total = ? WHERE id = ?",
            (total_produtos + total_cozinha, pedido_id),
        )
        conn.commit()
        conn.close()
        return True, "Total atualizado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def inserir_item_cozinha(nome: str, preco: float) -> Tuple[bool, str, int]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO cozinha_itens (nome, preco, data_cadastro) VALUES (?, ?, ?)",
            (nome, preco, datetime.now().strftime("%d/%m/%Y %H:%M")),
        )
        conn.commit()
        item_id = cursor.lastrowid
        conn.close()
        return True, "Item da cozinha cadastrado!", item_id
    except Exception as e:
        return False, f"Erro: {str(e)}", -1


def listar_itens_cozinha() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cozinha_itens ORDER BY nome")
    itens = cursor.fetchall()
    conn.close()
    return itens


def listar_vendas() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT pe.id AS pedido_id,
               pe.data_hora,
               pe.status,
               c.nome AS cliente,
               pi.quantidade,
               pi.preco_unitario,
               pi.subtotal,
               (p.nome || ' - ' || pm.marca) AS item_nome
        FROM pedido_itens pi
        JOIN produto_marcas pm ON pi.produto_marca_id = pm.id
        JOIN produtos p ON pm.produto_id = p.id
        JOIN pedidos pe ON pi.pedido_id = pe.id
        JOIN clientes c ON pe.cliente_id = c.id
        UNION ALL
        SELECT pe.id AS pedido_id,
               pe.data_hora,
               pe.status,
               c.nome AS cliente,
               pic.quantidade,
               pic.preco_unitario,
               pic.subtotal,
               ci.nome AS item_nome
        FROM pedido_itens_cozinha pic
        JOIN cozinha_itens ci ON pic.cozinha_item_id = ci.id
        JOIN pedidos pe ON pic.pedido_id = pe.id
        JOIN clientes c ON pe.cliente_id = c.id
        ORDER BY data_hora DESC
    """
    )
    vendas = cursor.fetchall()
    conn.close()
    return vendas


# ===== SANGRIA =====


def garantir_sangria_dia(data_referencia: str, saldo_inicial: float = 300) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM sangria_diaria WHERE data_referencia = ?",
            (data_referencia,),
        )
        existe = cursor.fetchone()
        if not existe:
            cursor.execute(
                """
                INSERT INTO sangria_diaria
                (data_referencia, saldo_inicial, total_vendas, total_sangria, saldo_final, atualizado_em)
                VALUES (?, ?, 0, 0, ?, ?)
                """,
                (
                    data_referencia,
                    float(saldo_inicial),
                    float(saldo_inicial),
                    datetime.now().strftime("%d/%m/%Y %H:%M"),
                ),
            )
        conn.commit()
        conn.close()
        return True, "Dia de sangria preparado."
    except Exception as e:
        return False, f"Erro: {str(e)}"


def atualizar_vendas_sangria(data_referencia: str) -> Tuple[bool, str]:
    try:
        garantir_sangria_dia(data_referencia)
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT COALESCE(SUM(total), 0) AS total_vendas_dia
            FROM pedidos
            WHERE status = 'pago'
              AND substr(data_hora, 1, 10) = ?
            """,
            (data_referencia,),
        )
        total_vendas_dia = float(cursor.fetchone()["total_vendas_dia"] or 0)

        cursor.execute(
            "SELECT saldo_inicial, total_sangria FROM sangria_diaria WHERE data_referencia = ?",
            (data_referencia,),
        )
        linha = cursor.fetchone()
        saldo_inicial = float(linha["saldo_inicial"] or 0)
        total_sangria = float(linha["total_sangria"] or 0)
        saldo_final = saldo_inicial + total_vendas_dia - total_sangria

        cursor.execute(
            """
            UPDATE sangria_diaria
            SET total_vendas = ?, saldo_final = ?, atualizado_em = ?
            WHERE data_referencia = ?
            """,
            (
                total_vendas_dia,
                saldo_final,
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                data_referencia,
            ),
        )
        conn.commit()
        conn.close()
        return True, "Vendas da sangria atualizadas."
    except Exception as e:
        return False, f"Erro: {str(e)}"


def registrar_movimento_sangria(
    data_referencia: str, valor: float, tipo: str = "retirada", observacao: str = ""
) -> Tuple[bool, str]:
    try:
        if valor <= 0:
            return False, "Valor deve ser maior que zero."

        garantir_sangria_dia(data_referencia)
        atualizar_vendas_sangria(data_referencia)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO sangria_movimentos (data_referencia, tipo, valor, observacao, data_hora)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                data_referencia,
                tipo,
                float(valor),
                observacao or "",
                datetime.now().strftime("%d/%m/%Y %H:%M"),
            ),
        )

        cursor.execute(
            """
            SELECT COALESCE(SUM(valor), 0) AS total_sangria
            FROM sangria_movimentos
            WHERE data_referencia = ? AND tipo = 'retirada'
            """,
            (data_referencia,),
        )
        total_sangria = float(cursor.fetchone()["total_sangria"] or 0)

        cursor.execute(
            "SELECT saldo_inicial, total_vendas FROM sangria_diaria WHERE data_referencia = ?",
            (data_referencia,),
        )
        linha = cursor.fetchone()
        saldo_inicial = float(linha["saldo_inicial"] or 0)
        total_vendas = float(linha["total_vendas"] or 0)
        saldo_final = saldo_inicial + total_vendas - total_sangria

        cursor.execute(
            """
            UPDATE sangria_diaria
            SET total_sangria = ?, saldo_final = ?, atualizado_em = ?
            WHERE data_referencia = ?
            """,
            (
                total_sangria,
                saldo_final,
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                data_referencia,
            ),
        )

        conn.commit()
        conn.close()
        return True, "Movimento de sangria registrado."
    except Exception as e:
        return False, f"Erro: {str(e)}"


def obter_sangria_dia(data_referencia: str):
    garantir_sangria_dia(data_referencia)
    atualizar_vendas_sangria(data_referencia)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM sangria_diaria WHERE data_referencia = ?",
        (data_referencia,),
    )
    linha = cursor.fetchone()
    conn.close()
    return linha


def listar_movimentos_sangria(data_referencia: str) -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT * FROM sangria_movimentos
        WHERE data_referencia = ?
        ORDER BY id DESC
        """,
        (data_referencia,),
    )
    movimentos = cursor.fetchall()
    conn.close()
    return movimentos


def listar_resumo_sangria_periodo(data_inicio: str, data_fim: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            COALESCE(SUM(total_vendas), 0) AS vendas_periodo,
            COALESCE(SUM(total_sangria), 0) AS sangria_periodo,
            COALESCE(SUM(saldo_final - saldo_inicial), 0) AS resultado_periodo
        FROM sangria_diaria
        WHERE data_referencia >= ? AND data_referencia <= ?
        """,
        (data_inicio, data_fim),
    )
    resumo = cursor.fetchone()
    conn.close()
    return resumo


def deletar_produto(produto_id: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """DELETE FROM historico_movimentacao
               WHERE produto_marca_id IN
               (SELECT id FROM produto_marcas WHERE produto_id = ?)""",
            (produto_id,),
        )
        cursor.execute("DELETE FROM produto_marcas WHERE produto_id = ?", (produto_id,))
        cursor.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        conn.commit()
        conn.close()
        return True, "Produto deletado com sucesso!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def atualizar_estoque_por_venda(marca_id: int, quantidade: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT quantidade FROM produto_marcas WHERE id = ?", (marca_id,))
        resultado = cursor.fetchone()
        if not resultado:
            conn.close()
            return False, "Marca nao encontrada"

        quantidade_atual = int(resultado[0] or 0)
        if quantidade_atual < quantidade:
            conn.close()
            return False, f"Estoque insuficiente! Disponivel: {quantidade_atual}"

        nova_quantidade = quantidade_atual - quantidade
        cursor.execute(
            "UPDATE produto_marcas SET quantidade = ? WHERE id = ?",
            (nova_quantidade, marca_id),
        )
        conn.commit()
        conn.close()
        return True, "Estoque atualizado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def obter_produto_por_id(produto_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))
    produto = cursor.fetchone()
    conn.close()
    return dict(produto) if produto else None


def atualizar_produto(produto_id: int, nome: str, categoria: str) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produtos SET nome = ?, categoria = ? WHERE id = ?",
            (nome, categoria, produto_id),
        )
        conn.commit()
        conn.close()
        return True, "Produto atualizado!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def atualizar_marca(
    marca_id: int, marca: str, preco: float, data_validade: str
) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produto_marcas SET marca = ?, preco_unitario = ?, data_validade = ? WHERE id = ?",
            (marca, preco, data_validade, marca_id),
        )
        conn.commit()
        conn.close()
        return True, "Marca atualizada!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def deletar_marca(marca_id: int) -> Tuple[bool, str]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM historico_movimentacao WHERE produto_marca_id = ?", (marca_id,)
        )
        cursor.execute("DELETE FROM produto_marcas WHERE id = ?", (marca_id,))
        conn.commit()
        conn.close()
        return True, "Marca deletada!"
    except Exception as e:
        return False, f"Erro: {str(e)}"


def listar_todos_produtos_com_marcas() -> List:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT p.id AS produto_id, p.nome, p.categoria, p.data_criacao,
               pm.id AS marca_id, pm.codigo, pm.marca, pm.preco_unitario,
               pm.quantidade, pm.data_cadastro, pm.data_validade
        FROM produtos p
        LEFT JOIN produto_marcas pm ON p.id = pm.produto_id
        WHERE pm.id IS NOT NULL
        ORDER BY p.nome, pm.marca
    """
    )
    produtos = cursor.fetchall()
    conn.close()
    return produtos
