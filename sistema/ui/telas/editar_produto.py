"""
Tela de Edicao Completa do Produto
"""

import flet as ft
from database import (
    deletar_marca,
    deletar_produto,
    get_connection,
    inserir_marca_produto,
    listar_historico_produto,
    listar_marcas_produto,
)
from ui.componentes import COR_PRIMARIA


def criar_tela_editar_produto(page, produto_id=None, mudar_tela_fn=None):
    """Tela para editar o produto completo e suas marcas"""

    def voltar_a_editar(e=None):
        if mudar_tela_fn:
            mudar_tela_fn("editar")
            return
        conteudo = page.data.get("conteudo")
        if conteudo:
            from ui.telas.editar import criar_tela_editar

            conteudo.controls.clear()
            conteudo.controls.append(criar_tela_editar(page, mudar_tela_fn))
            page.update()

    if not produto_id:
        return ft.Column([ft.Text("Produto nao selecionado.", color=ft.Colors.RED)])

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))
    produto = cursor.fetchone()
    conn.close()

    if not produto:
        return ft.Column([ft.Text("Produto nao encontrado.", color=ft.Colors.RED)])

    campo_nome = ft.TextField(label="Nome do Produto", value=produto["nome"], width=400)
    campo_categoria = ft.TextField(
        label="Categoria", value=produto["categoria"], width=400
    )

    novo_codigo = ft.TextField(label="Codigo", width=180)
    nova_marca = ft.TextField(label="Nova Marca", width=200)
    novo_preco = ft.TextField(label="Preco Unitario", width=150, keyboard_type="number")
    nova_qtd = ft.TextField(label="Quantidade", width=130, keyboard_type="number", value="0")
    nova_validade = ft.TextField(label="Validade (DD/MM/YYYY)", width=220)
    msg_nova_marca = ft.Text("", size=12)

    marcas_list = ft.Column(spacing=10, expand=True)
    historico_container = ft.Column(spacing=8)

    def salvar_produto(e):
        if not campo_nome.value.strip():
            page.snack_bar = ft.SnackBar(ft.Text("Nome do produto eh obrigatorio."))
            page.snack_bar.open = True
            page.update()
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produtos SET nome = ?, categoria = ? WHERE id = ?",
            (campo_nome.value.strip(), campo_categoria.value.strip(), produto_id),
        )
        conn.commit()
        conn.close()

        page.snack_bar = ft.SnackBar(ft.Text("Produto atualizado com sucesso."))
        page.snack_bar.open = True
        page.update()

    def excluir_produto(e):
        sucesso, msg = deletar_produto(produto_id)
        page.snack_bar = ft.SnackBar(ft.Text(msg if sucesso else f"Erro: {msg}"))
        page.snack_bar.open = True
        page.update()
        if sucesso:
            voltar_a_editar()

    def atualizar_historico():
        historico = listar_historico_produto(produto_id)
        if not historico:
            historico_container.controls = [
                ft.Text("Sem historico para este produto.", color=ft.Colors.GREY_700)
            ]
            return

        historico_container.controls = []
        for item in historico:
            historico_container.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                f"{item['tipo'].upper()} | Marca: {item['marca']}",
                                size=11,
                                weight="bold",
                            ),
                            ft.Text(
                                f"Quantidade: {item['quantidade']} | Data: {item['data_hora']}",
                                size=10,
                                color=ft.Colors.GREY_700,
                            ),
                            ft.Text(
                                f"Motivo: {item['motivo'] or '-'}",
                                size=10,
                                color=ft.Colors.GREY_700,
                            ),
                        ],
                        spacing=2,
                    ),
                    padding=8,
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=6,
                )
            )

    def deletar_uma_marca(marca_id):
        sucesso, msg = deletar_marca(marca_id)
        page.snack_bar = ft.SnackBar(ft.Text(msg if sucesso else f"Erro: {msg}"))
        page.snack_bar.open = True
        atualizar_marcas()
        page.update()

    def atualizar_marcas(e=None):
        marcas = listar_marcas_produto(produto_id)
        marcas_list.controls = [
            ft.Text("Marcas e Registros", size=14, weight="bold", color=COR_PRIMARIA)
        ]
        for marca in marcas:
            campo_codigo = ft.TextField(
                label="Codigo", value=marca["codigo"] or "", width=160
            )
            campo_nome_marca = ft.TextField(
                label="Marca", value=marca["marca"], width=220
            )
            campo_preco = ft.TextField(
                label="Preco Unitario",
                value=str(float(marca["preco_unitario"] or 0)),
                keyboard_type="number",
                width=170,
            )
            campo_qtd = ft.TextField(
                label="Quantidade",
                value=str(int(marca["quantidade"] or 0)),
                keyboard_type="number",
                width=130,
            )
            campo_validade = ft.TextField(
                label="Validade (DD/MM/YYYY)",
                value=marca["data_validade"] or "",
                width=210,
            )

            def criar_salvar_registro(
                marca_id,
                field_codigo,
                field_nome_marca,
                field_preco,
                field_qtd,
                field_validade,
            ):
                def salvar_registro(e):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute(
                            """
                            UPDATE produto_marcas
                            SET codigo = ?, marca = ?, preco_unitario = ?, quantidade = ?, data_validade = ?
                            WHERE id = ?
                            """,
                            (
                                (field_codigo.value or "").strip() or f"PROD{produto_id}",
                                (field_nome_marca.value or "").strip(),
                                float(field_preco.value or 0),
                                int(field_qtd.value or 0),
                                (field_validade.value or "").strip(),
                                marca_id,
                            ),
                        )
                        conn.commit()
                        conn.close()
                        page.snack_bar = ft.SnackBar(ft.Text("Registro atualizado."))
                        page.snack_bar.open = True
                        atualizar_marcas()
                    except Exception as ex:
                        page.snack_bar = ft.SnackBar(
                            ft.Text(f"Erro ao atualizar registro: {str(ex)}")
                        )
                        page.snack_bar.open = True
                        page.update()

                return salvar_registro

            marcas_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                f"Registro de Marca | ID: {marca['id']} | Cadastro: {marca['data_cadastro'] or 'N/A'}",
                                size=10,
                                color=ft.Colors.GREY_700,
                            ),
                            ft.Row(
                                [campo_codigo, campo_nome_marca, campo_preco, campo_qtd],
                                wrap=True,
                            ),
                            ft.Row([campo_validade], wrap=True),
                            ft.Row(
                                [
                                    ft.ElevatedButton(
                                        "Salvar Registro",
                                        on_click=criar_salvar_registro(
                                            marca["id"],
                                            campo_codigo,
                                            campo_nome_marca,
                                            campo_preco,
                                            campo_qtd,
                                            campo_validade,
                                        ),
                                        color=ft.Colors.WHITE,
                                        bgcolor=COR_PRIMARIA,
                                    ),
                                    ft.ElevatedButton(
                                        "Deletar Registro",
                                        on_click=lambda e, mid=marca["id"]: deletar_uma_marca(
                                            mid
                                        ),
                                        color=ft.Colors.WHITE,
                                        bgcolor=ft.Colors.RED,
                                    ),
                                ],
                                wrap=True,
                                spacing=8,
                            ),
                        ],
                        spacing=8,
                    ),
                    padding=10,
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=5,
                )
            )
        atualizar_historico()
        page.update()

    def adicionar_nova_marca(e):
        if not nova_marca.value or not novo_preco.value:
            msg_nova_marca.value = "Preencha marca e preco."
            msg_nova_marca.color = ft.Colors.RED
            page.update()
            return

        sucesso, msg, _ = inserir_marca_produto(
            produto_id,
            novo_codigo.value or f"PROD{produto_id}",
            nova_marca.value,
            float(novo_preco.value or 0),
            int(nova_qtd.value or 0),
            nova_validade.value,
        )
        msg_nova_marca.value = msg if sucesso else f"Erro: {msg}"
        msg_nova_marca.color = ft.Colors.GREEN if sucesso else ft.Colors.RED

        if sucesso:
            novo_codigo.value = ""
            nova_marca.value = ""
            novo_preco.value = ""
            nova_qtd.value = "0"
            nova_validade.value = ""
            atualizar_marcas()
        page.update()

    atualizar_marcas()

    return ft.Container(
        padding=20,
        expand=True,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(
                            "Editar Produto Completo",
                            size=22,
                            weight="bold",
                            color=COR_PRIMARIA,
                        ),
                        ft.Row(
                            [
                                ft.ElevatedButton(
                                    "Refresh",
                                    on_click=atualizar_marcas,
                                    color=ft.Colors.WHITE,
                                    bgcolor=COR_PRIMARIA,
                                ),
                                ft.IconButton(ft.Icons.ARROW_BACK, on_click=voltar_a_editar),
                            ]
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Divider(),
                ft.Text("Informacoes do Produto", size=14, weight="bold"),
                ft.Column([campo_nome, campo_categoria], spacing=12),
                ft.Row(
                    [
                        ft.ElevatedButton(
                            "Salvar Produto",
                            on_click=salvar_produto,
                            color=ft.Colors.WHITE,
                            bgcolor=ft.Colors.GREEN,
                        ),
                        ft.ElevatedButton(
                            "Deletar Produto",
                            on_click=excluir_produto,
                            color=ft.Colors.WHITE,
                            bgcolor=ft.Colors.RED,
                        ),
                    ],
                    spacing=8,
                ),
                ft.Divider(),
                ft.Text("Adicionar Nova Marca", size=14, weight="bold", color=COR_PRIMARIA),
                ft.Card(
                    content=ft.Container(
                        padding=15,
                        content=ft.Column(
                            [
                                ft.Row([novo_codigo, nova_marca, novo_preco, nova_qtd], wrap=True),
                                ft.Row([nova_validade], wrap=True),
                                ft.ElevatedButton(
                                    "Adicionar Marca",
                                    on_click=adicionar_nova_marca,
                                    color=ft.Colors.WHITE,
                                    bgcolor=COR_PRIMARIA,
                                ),
                                msg_nova_marca,
                            ],
                            spacing=10,
                        ),
                    )
                ),
                ft.Divider(),
                ft.Container(
                    content=marcas_list,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=8,
                    padding=12,
                ),
                ft.Divider(),
                ft.Text("Historico do Produto", size=14, weight="bold", color=COR_PRIMARIA),
                ft.Container(
                    content=historico_container,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=8,
                    padding=12,
                    height=220,
                ),
            ],
            spacing=15,
            expand=True,
            scroll="auto",
        ),
    )
