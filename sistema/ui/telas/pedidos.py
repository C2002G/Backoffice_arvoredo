"""
Tela de Registro e Edicao de Pedidos
"""

import flet as ft
from database import (
    adicionar_estoque_marca,
    adicionar_historico,
    adicionar_item_pedido,
    adicionar_item_pedido_cozinha,
    atualizar_estoque_por_venda,
    atualizar_pedido,
    atualizar_total_pedido,
    inserir_pedido,
    limpar_itens_pedido,
    listar_clientes,
    listar_itens_cozinha,
    listar_itens_pedido_completo,
    listar_marcas_produto,
    listar_pedidos,
    listar_produtos,
    obter_marca_por_id,
)
from ui.componentes import COR_PRIMARIA


def criar_tela_pedidos(page):
    """Tela para criar e editar pedidos com itens de produto e cozinha"""

    pedido_dd = ft.Dropdown(label="Pedido", width=360)
    clientes_dd = ft.Dropdown(label="Cliente", width=320)
    status_dd = ft.Dropdown(
        label="Status",
        width=180,
        options=[
            ft.dropdown.Option("consumindo"),
            ft.dropdown.Option("pago"),
            ft.dropdown.Option("fiado"),
        ],
        value="consumindo",
    )

    tipo_item_dd = ft.Dropdown(
        label="Tipo de Item",
        width=170,
        options=[ft.dropdown.Option("produto"), ft.dropdown.Option("cozinha")],
        value="produto",
    )
    produtos_dd = ft.Dropdown(label="Produto", width=280)
    marcas_dd = ft.Dropdown(label="Marca", width=320)
    cozinha_dd = ft.Dropdown(label="Item da Cozinha", width=320)
    seletor_item_container = ft.Row([], wrap=True, spacing=10)

    qtd_item = ft.TextField(label="Quantidade", width=130, keyboard_type="number", value="1")
    obs_item = ft.TextField(label="Observacao", width=260)
    msg_status = ft.Text("", size=12)

    pedido_itens_list = ft.ListView(spacing=8, expand=True)
    total_texto = ft.Text("Total: R$ 0,00", size=16, weight="bold", color=COR_PRIMARIA)

    itens_pedido = []
    pedido_atual_id = [None]

    def render_itens():
        pedido_itens_list.controls.clear()
        total = 0.0
        for idx, item in enumerate(itens_pedido):
            total += float(item["subtotal"] or 0)
            pedido_itens_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(
                                        f"{item['nome']} x {item['qtd']}",
                                        weight="bold",
                                        size=12,
                                    ),
                                    ft.Text(
                                        f"Tipo: {item['tipo']} | R$ {item['subtotal']:.2f}",
                                        size=10,
                                        color=ft.Colors.GREY_700,
                                    ),
                                ],
                                expand=True,
                            ),
                            ft.IconButton(
                                ft.Icons.DELETE,
                                tooltip="Remover item",
                                on_click=lambda e, i=idx: remover_item(i),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=8,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=6,
                    bgcolor=ft.Colors.WHITE,
                )
            )
        total_texto.value = f"Total: R$ {total:.2f}"
        page.update()

    def remover_item(index):
        if 0 <= index < len(itens_pedido):
            itens_pedido.pop(index)
            render_itens()

    def atualizar_clientes_dd():
        clientes_dd.options = [
            ft.dropdown.Option(str(cliente["id"]), cliente["nome"])
            for cliente in listar_clientes()
        ]
        if not clientes_dd.value and clientes_dd.options:
            clientes_dd.value = clientes_dd.options[0].key

    def atualizar_produtos_dd():
        produtos = listar_produtos()
        produtos_dd.options = [ft.dropdown.Option(str(p["id"]), p["nome"]) for p in produtos]
        if produtos_dd.options:
            produtos_dd.value = produtos_dd.options[0].key
        atualizar_marcas_dd()

    def atualizar_marcas_dd(e=None):
        marcas_dd.options = []
        if produtos_dd.value:
            marcas = listar_marcas_produto(int(produtos_dd.value))
            marcas_dd.options = [
                ft.dropdown.Option(
                    str(m["id"]),
                    f"{m['marca']} (R$ {float(m['preco_unitario'] or 0):.2f})",
                )
                for m in marcas
            ]
            if marcas_dd.options:
                marcas_dd.value = marcas_dd.options[0].key
        page.update()

    def atualizar_cozinha_dd():
        cozinha = listar_itens_cozinha()
        cozinha_dd.options = [
            ft.dropdown.Option(
                str(item["id"]), f"{item['nome']} (R$ {float(item['preco'] or 0):.2f})"
            )
            for item in cozinha
        ]
        if cozinha_dd.options:
            cozinha_dd.value = cozinha_dd.options[0].key

    def atualizar_pedidos_dd():
        options = [ft.dropdown.Option("novo", "Novo Pedido")]
        for pedido in listar_pedidos():
            options.append(
                ft.dropdown.Option(
                    str(pedido["id"]),
                    f"#{pedido['id']} - {pedido['cliente']} ({pedido['status']})",
                )
            )
        pedido_dd.options = options
        if not pedido_dd.value:
            pedido_dd.value = "novo"

    def alternar_tipo_item(e=None):
        tipo = tipo_item_dd.value or "produto"
        if tipo == "cozinha":
            seletor_item_container.controls = [cozinha_dd]
        else:
            seletor_item_container.controls = [produtos_dd, marcas_dd]
            atualizar_marcas_dd()
        page.update()

    def carregar_pedido(e=None):
        valor = pedido_dd.value or "novo"
        itens_pedido.clear()
        if valor == "novo":
            pedido_atual_id[0] = None
            status_dd.value = "consumindo"
            render_itens()
            page.update()
            return

        pedido_id = int(valor)
        pedido_atual_id[0] = pedido_id
        pedido_info = next((p for p in listar_pedidos() if p["id"] == pedido_id), None)
        if pedido_info:
            clientes_dd.value = str(pedido_info["cliente_id"])
            status_dd.value = pedido_info["status"] or "consumindo"

        for item in listar_itens_pedido_completo(pedido_id):
            itens_pedido.append(
                {
                    "tipo": item["tipo"],
                    "item_id": int(item["item_id"]),
                    "nome": item["nome"],
                    "qtd": int(item["quantidade"] or 0),
                    "preco": float(item["preco_unitario"] or 0),
                    "subtotal": float(item["subtotal"] or 0),
                    "obs": item["observacao"] or "",
                }
            )
        render_itens()

    def adicionar_item_ui(e):
        if not clientes_dd.value:
            msg_status.value = "Selecione um cliente."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        try:
            qtd = int(qtd_item.value or "1")
            if qtd <= 0:
                raise ValueError
        except ValueError:
            msg_status.value = "Quantidade invalida."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        if (tipo_item_dd.value or "produto") == "cozinha":
            if not cozinha_dd.value:
                msg_status.value = "Selecione item da cozinha."
                msg_status.color = ft.Colors.RED
                page.update()
                return

            cozinha_item = next(
                (x for x in listar_itens_cozinha() if str(x["id"]) == str(cozinha_dd.value)),
                None,
            )
            if not cozinha_item:
                msg_status.value = "Item de cozinha invalido."
                msg_status.color = ft.Colors.RED
                page.update()
                return

            nome_item = cozinha_item["nome"]
            preco = float(cozinha_item["preco"] or 0)
            item_id = int(cozinha_item["id"])
            tipo = "cozinha"
        else:
            if not produtos_dd.value:
                msg_status.value = "Selecione o produto."
                msg_status.color = ft.Colors.RED
                page.update()
                return

            if not marcas_dd.value:
                msg_status.value = "Selecione a marca."
                msg_status.color = ft.Colors.RED
                page.update()
                return

            marcas = listar_marcas_produto(int(produtos_dd.value))
            marca_info = next((m for m in marcas if str(m["id"]) == str(marcas_dd.value)), None)
            if not marca_info:
                msg_status.value = "Marca invalida."
                msg_status.color = ft.Colors.RED
                page.update()
                return

            produto_nome = next(
                (p["nome"] for p in listar_produtos() if str(p["id"]) == str(produtos_dd.value)),
                "Produto",
            )
            nome_item = f"{produto_nome} - {marca_info['marca']}"
            preco = float(marca_info["preco_unitario"] or 0)
            item_id = int(marca_info["id"])
            tipo = "produto"

        subtotal = qtd * preco
        itens_pedido.append(
            {
                "tipo": tipo,
                "item_id": item_id,
                "nome": nome_item,
                "qtd": qtd,
                "preco": preco,
                "subtotal": subtotal,
                "obs": obs_item.value or "",
            }
        )
        qtd_item.value = "1"
        obs_item.value = ""
        msg_status.value = "Item adicionado."
        msg_status.color = ft.Colors.GREEN
        render_itens()

    def salvar_pedido_ui(e):
        if not clientes_dd.value:
            msg_status.value = "Selecione um cliente."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        if not itens_pedido:
            msg_status.value = "Adicione ao menos um item no pedido."
            msg_status.color = ft.Colors.RED
            page.update()
            return

        criando_novo = pedido_atual_id[0] is None

        if criando_novo:
            # Pre-validacao de estoque por marca para evitar salvar parcial.
            demanda = {}
            for item in itens_pedido:
                if item["tipo"] == "produto":
                    demanda[item["item_id"]] = demanda.get(item["item_id"], 0) + int(
                        item["qtd"] or 0
                    )

            for marca_id, qtd_demandada in demanda.items():
                marca = obter_marca_por_id(marca_id)
                qtd_disponivel = int(marca["quantidade"] or 0) if marca else 0
                if qtd_disponivel < qtd_demandada:
                    msg_status.value = (
                        f"Estoque insuficiente para marca {marca_id}. Disponivel: {qtd_disponivel}"
                    )
                    msg_status.color = ft.Colors.RED
                    page.update()
                    return

            sucesso, msg, pedido_id = inserir_pedido(
                int(clientes_dd.value), status_dd.value or "consumindo"
            )
            if not sucesso:
                msg_status.value = f"Erro ao criar pedido: {msg}"
                msg_status.color = ft.Colors.RED
                page.update()
                return
            pedido_atual_id[0] = pedido_id
        else:
            pedido_id = int(pedido_atual_id[0])
            itens_antigos = listar_itens_pedido_completo(pedido_id)

            old_map = {}
            for antigo in itens_antigos:
                if antigo["tipo"] == "produto":
                    marca_id = int(antigo["item_id"])
                    old_map[marca_id] = old_map.get(marca_id, 0) + int(
                        antigo["quantidade"] or 0
                    )

            new_map = {}
            for novo in itens_pedido:
                if novo["tipo"] == "produto":
                    marca_id = int(novo["item_id"])
                    new_map[marca_id] = new_map.get(marca_id, 0) + int(novo["qtd"] or 0)

            # Pre-validacao apenas da diferenca que aumenta consumo.
            for marca_id, qtd_nova in new_map.items():
                qtd_antiga = old_map.get(marca_id, 0)
                diff = qtd_nova - qtd_antiga
                if diff > 0:
                    marca = obter_marca_por_id(marca_id)
                    qtd_disponivel = int(marca["quantidade"] or 0) if marca else 0
                    if qtd_disponivel < diff:
                        msg_status.value = (
                            f"Estoque insuficiente para marca {marca_id}. Disponivel: {qtd_disponivel}"
                        )
                        msg_status.color = ft.Colors.RED
                        page.update()
                        return

            atualizar_pedido(pedido_id, int(clientes_dd.value), status_dd.value or "consumindo")
            limpar_itens_pedido(pedido_id)

            # Aplica ajuste diferencial de estoque (novo - antigo).
            all_ids = set(old_map.keys()) | set(new_map.keys())
            for marca_id in all_ids:
                diff = new_map.get(marca_id, 0) - old_map.get(marca_id, 0)
                if diff > 0:
                    atualizar_estoque_por_venda(marca_id, diff)
                    adicionar_historico(marca_id, "saida", diff, "Ajuste ao editar pedido")
                elif diff < 0:
                    adicionar_estoque_marca(marca_id, -diff)
                    adicionar_historico(
                        marca_id, "entrada", -diff, "Ajuste ao editar pedido"
                    )

        # Aplica os novos itens e baixa estoque de produtos.
        for item in itens_pedido:
            if item["tipo"] == "produto":
                if criando_novo:
                    atualizar_estoque_por_venda(item["item_id"], item["qtd"])
                    adicionar_historico(item["item_id"], "saida", item["qtd"], "Pedido")

                adicionar_item_pedido(
                    pedido_id,
                    item["item_id"],
                    item["qtd"],
                    item["preco"],
                    item["obs"],
                )
            else:
                adicionar_item_pedido_cozinha(
                    pedido_id,
                    item["item_id"],
                    item["qtd"],
                    item["preco"],
                    item["obs"],
                )

        atualizar_total_pedido(pedido_id)
        atualizar_pedidos_dd()
        pedido_dd.value = str(pedido_id)
        msg_status.value = "Pedido salvo com sucesso."
        msg_status.color = ft.Colors.GREEN
        page.update()

    def novo_pedido(e):
        pedido_dd.value = "novo"
        pedido_atual_id[0] = None
        itens_pedido.clear()
        status_dd.value = "consumindo"
        render_itens()
        page.update()

    def refresh_tela(e=None):
        atualizar_clientes_dd()
        atualizar_produtos_dd()
        atualizar_cozinha_dd()
        atualizar_pedidos_dd()
        alternar_tipo_item()
        page.update()

    produtos_dd.on_change = atualizar_marcas_dd
    tipo_item_dd.on_change = alternar_tipo_item
    pedido_dd.on_change = carregar_pedido

    refresh_tela()
    render_itens()

    return ft.Column(
        [
            ft.Row(
                [
                    ft.Text("Registrar Pedidos", size=22, weight="bold", color=COR_PRIMARIA),
                    ft.ElevatedButton(
                        "Refresh",
                        on_click=refresh_tela,
                        color=ft.Colors.WHITE,
                        bgcolor=COR_PRIMARIA,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Divider(),
            ft.Card(
                content=ft.Container(
                    padding=20,
                    content=ft.Column(
                        [
                            ft.Row(
                                [pedido_dd, ft.OutlinedButton("Novo Pedido", on_click=novo_pedido)],
                                wrap=True,
                            ),
                            ft.Row([clientes_dd, status_dd], wrap=True),
                            ft.Row([tipo_item_dd], wrap=True),
                            seletor_item_container,
                            ft.Row([qtd_item, obs_item], wrap=True),
                            ft.ElevatedButton(
                                "Adicionar Item",
                                on_click=adicionar_item_ui,
                                color=ft.Colors.WHITE,
                                bgcolor=COR_PRIMARIA,
                                width=240,
                            ),
                            msg_status,
                        ],
                        spacing=10,
                    ),
                )
            ),
            ft.Text("Itens do Pedido", size=16, weight="bold", color=COR_PRIMARIA),
            ft.Container(content=pedido_itens_list, expand=True, height=300),
            total_texto,
            ft.ElevatedButton(
                "Salvar Pedido",
                on_click=salvar_pedido_ui,
                color=ft.Colors.WHITE,
                bgcolor=COR_PRIMARIA,
                width=250,
                height=45,
            ),
        ],
        spacing=15,
        expand=True,
        scroll="auto",
    )
