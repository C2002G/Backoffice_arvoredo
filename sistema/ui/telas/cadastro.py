"""
Tela de Cadastro de Produtos
"""

import re
import flet as ft
from database import (
    get_connection,
    listar_produtos,
    listar_registros_cadastro,
    inserir_produto,
    listar_marcas_produto,
    inserir_marca_produto,
    atualizar_quantidade_marca,
    buscar_marca_por_produto_e_marca,
    adicionar_historico,
)
from ui.componentes import COR_PRIMARIA


def criar_tela_cadastro(page, atualizar_fn, mudar_tela_fn):
    """Tela para cadastrar novos produtos e suas marcas"""

    nome_prod_value = [None]

    def on_nome_change(e):
        if nome_prod.value:
            match = re.match(r"^(.+?)\s*\(\s*\d+\s*un\s*\)$", nome_prod.value)
            if match:
                nome_prod_value[0] = match.group(1).strip()
            else:
                nome_prod_value[0] = nome_prod.value.strip()
        else:
            nome_prod_value[0] = None

    nome_prod = ft.AutoComplete(
        width=300,
        suggestions=[],
        on_change=on_nome_change,
    )
    nome_prod_label = ft.Text("Nome do Produto", size=11, weight="bold")
    categoria_dd = ft.Dropdown(
        label="Categoria",
        width=200,
        options=[
            ft.dropdown.Option("Mercado"),
            ft.dropdown.Option("Lancheria"),
            ft.dropdown.Option("Bebidas"),
            ft.dropdown.Option("Alimentos"),
        ],
    )

    codigo_marca = ft.TextField(label="Código", width=150)
    marca_nome = ft.TextField(label="Marca", width=150)
    preco_un = ft.TextField(label="Preço Unitário", width=150, keyboard_type="number")
    qtd_marca = ft.TextField(
        label="Quantidade", width=150, keyboard_type="number", value="0"
    )
    validade = ft.TextField(
        label="Validade (DD/MM/YYYY)", width=150, hint_text="Ex: 31/12/2025"
    )

    msg_status = ft.Text("", color=ft.Colors.RED)

    def cadastrar(e):
        nome_prod_clean = (
            nome_prod_value[0]
            if nome_prod_value[0]
            else (nome_prod.value.strip() if nome_prod.value else "")
        )

        if (
            not nome_prod_clean
            or not categoria_dd.value
            or not marca_nome.value
            or not validade.value
        ):
            msg_status.value = "❌ Preencha todos os campos!"
            msg_status.color = ft.Colors.RED
            page.update()
            return

        produtos = listar_produtos()
        produto_existente = None
        for prod in produtos:
            if prod["nome"].strip().lower() == nome_prod_clean.lower():
                produto_existente = prod
                break

        if produto_existente:
            prod_id = produto_existente["id"]
            msg_status.value = f"✅ Adicionando/atualizando produto existente: {nome_prod_clean}"
            msg_status.color = ft.Colors.GREEN
        else:
            sucesso, msg, prod_id = inserir_produto(
                nome_prod_clean, categoria_dd.value
            )
            if not sucesso:
                msg_status.value = f"❌ {msg}"
                msg_status.color = ft.Colors.RED
                page.update()
                return

        marca_existente = buscar_marca_por_produto_e_marca(prod_id, marca_nome.value)
        quantidade = int(qtd_marca.value or 0)
        preco = float(preco_un.value or 0)
        marca_id_registro = None

        if marca_existente:
            nova_qtd = (marca_existente["quantidade"] or 0) + quantidade
            marca_id_registro = marca_existente["id"]
            atualizar_quantidade_marca(marca_id_registro, nova_qtd)

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE produto_marcas SET preco_unitario = ?, data_validade = ? WHERE id = ?",
                (preco, validade.value, marca_id_registro),
            )
            conn.commit()
            conn.close()

            msg_status.value = f"✅ Produto atualizado: {nome_prod_clean} | Marca {marca_nome.value} (+{quantidade})"
            msg_status.color = ft.Colors.GREEN
        else:
            codigo = (
                codigo_marca.value.strip()
                if codigo_marca.value.strip()
                else f"PROD{prod_id}"
            )
            sucesso2, msg2, marca_id = inserir_marca_produto(
                prod_id,
                codigo,
                marca_nome.value.strip(),
                preco,
                quantidade,
                validade.value,
            )

            if not sucesso2 or marca_id == -1:
                msg_status.value = f"❌ {msg}"
                msg_status.color = ft.Colors.RED
                page.update()
                return

            marca_id_registro = marca_id
            msg_status.value = f"✅ Marca adicionada: {nome_prod_clean} - {marca_nome.value.strip()} (qtd {quantidade})"
            msg_status.color = ft.Colors.GREEN

        if marca_id_registro and quantidade > 0:
            adicionar_historico(
                marca_id_registro,
                "entrada",
                quantidade,
                "Cadastro de produto",
            )

        nome_prod.value = ""
        nome_prod_value[0] = None
        categoria_dd.value = ""
        marca_nome.value = ""
        preco_un.value = ""
        qtd_marca.value = "0"
        codigo_marca.value = ""
        validade.value = ""

        atualizar_fn()
        page.update()

    # Listar produtos
    produtos_list = ft.ListView(spacing=10, expand=True)

    def editar_produto(produto_id):
        """Navega para tela de editar com produto selecionado"""
        mudar_tela_fn("editar")

    def atualizar_lista():
        produtos_list.controls.clear()
        produtos = listar_produtos()
        registros = listar_registros_cadastro()

        seen_nomes = set()
        sugestoes = []
        for p in produtos:
            nome_normalizado = p["nome"].strip().lower()
            if nome_normalizado not in seen_nomes:
                seen_nomes.add(nome_normalizado)
                qtd = p["quantidade_total"] or 0
                if qtd > 0:
                    value = f"{p['nome']} ({qtd} un)"
                else:
                    value = p["nome"]
                sugestoes.append(ft.AutoCompleteSuggestion(key=p["nome"], value=value))
        
        nome_prod.suggestions = sugestoes

        for registro in registros:
            produtos_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(
                                        f"{registro['nome']} - {registro['marca']}",
                                        weight="bold",
                                        size=14,
                                    ),
                                    ft.Text(
                                        f"Categoria: {registro['categoria']}",
                                        size=11,
                                        color=ft.Colors.GREY_700,
                                    ),
                                    ft.Text(
                                        f"Registro: {registro['quantidade']} un adicionada(s)",
                                        size=11,
                                        color=ft.Colors.GREY_700,
                                    ),
                                    ft.Text(
                                        f"Preço unitário: R$ {registro['preco_unitario'] or 0:.2f}",
                                        weight="bold",
                                        color=COR_PRIMARIA,
                                    ),
                                    ft.Text(
                                        f"Data Registro: {registro['data_hora'] or 'N/A'} | Validade: {registro['data_validade'] or 'N/A'}",
                                        size=10,
                                        color=ft.Colors.GREY_700,
                                    ),
                                ],
                                spacing=5,
                                expand=True,
                            ),
                            ft.ElevatedButton(
                                "✏️ Editar",
                                width=80,
                                height=40,
                                on_click=lambda e, pid=registro["produto_id"]: editar_produto(pid),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=8,
                    padding=10,
                    bgcolor=ft.Colors.WHITE,
                )
            )

        if not registros:
            produtos_list.controls.append(
                ft.Container(
                    content=ft.Text(
                        "Nenhum registro de cadastro encontrado.",
                        color=ft.Colors.GREY_700,
                    ),
                    padding=20,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=8,
                )
            )
        page.update()

    # Primeira atualização
    atualizar_lista()

    tela = ft.Column(
        [
            ft.Text(
                "📦 Cadastrar Produtos", size=22, weight="bold", color=COR_PRIMARIA
            ),
            ft.Divider(),
            ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("Adicionar Novo Produto", size=18, weight="bold"),
                            ft.Row(
                                [ft.Column([nome_prod_label, nome_prod]), categoria_dd],
                                wrap=True,
                            ),
                            ft.Row(
                                [codigo_marca, marca_nome, preco_un, qtd_marca],
                                wrap=True,
                            ),
                            ft.Row([validade], wrap=True),
                            ft.ElevatedButton(
                                "➕ Cadastrar Produto",
                                on_click=cadastrar,
                                color=ft.Colors.WHITE,
                                bgcolor=COR_PRIMARIA,
                                width=300,
                                height=50,
                            ),
                            msg_status,
                        ],
                        spacing=10,
                    ),
                    padding=20,
                )
            ),
            ft.Divider(),
            ft.Row(
                [
                    ft.Text(
                        "Produtos Cadastrados",
                        size=18,
                        weight="bold",
                        color=COR_PRIMARIA,
                    ),
                    ft.IconButton(
                        icon=ft.Icons.REFRESH,
                        icon_size=24,
                        tooltip="Atualizar lista",
                        on_click=lambda e: atualizar_lista(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Container(content=produtos_list, expand=True, height=400),
        ],
        spacing=15,
        expand=True,
        scroll="auto",
    )

    # Retornar função de atualização
    tela.atualizar = atualizar_lista
    return tela
