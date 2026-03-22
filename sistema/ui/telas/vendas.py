"""
Tela de Registro de Vendas
"""
import flet as ft
from database import listar_vendas, listar_produtos, listar_marcas_produto, atualizar_quantidade_marca, adicionar_historico
from ui.componentes import COR_PRIMARIA

def criar_tela_vendas(page):
    """Tela para visualizar histórico de vendas e registrar vendas rápidas"""

    produto_dd = ft.Dropdown(label="Produto", width=300)
    marca_dd = ft.Dropdown(label="Marca", width=300)
    qtd_venda = ft.TextField(label="Quantidade", width=150, keyboard_type="number", value="1")
    msg_venda = ft.Text("", size=12)

    vendas_lista = ft.ListView(spacing=10, expand=True)

    def atualizar_produtos():
        produto_dd.options.clear()
        for prod in listar_produtos():
            produto_dd.options.append(
                ft.dropdown.Option(str(prod["id"]), prod["nome"])
            )
        page.update()

    def atualizar_marcas(e=None):
        marca_dd.options.clear()
        if produto_dd.value:
            for marca in listar_marcas_produto(int(produto_dd.value)):
                marca_dd.options.append(
                    ft.dropdown.Option(
                        str(marca["id"]),
                        f"{marca['marca']} - R$ {marca['preco_unitario']:.2f} (Est: {marca['quantidade']})"
                    )
                )
        page.update()

    produto_dd.on_change = atualizar_marcas
    atualizar_produtos()

    def registrar_venda_rapida(e):
        if not marca_dd.value:
            msg_venda.value = "❌ Selecione uma marca!"
            msg_venda.color = ft.Colors.RED
            page.update()
            return

        try:
            quantidade = int(qtd_venda.value or 1)
            marca_id = int(marca_dd.value)

            marcas = listar_marcas_produto(int(produto_dd.value))
            marca_info = [m for m in marcas if m["id"] == marca_id][0]

            if marca_info["quantidade"] < quantidade:
                msg_venda.value = f"❌ Estoque insuficiente! Disponível: {marca_info['quantidade']}"
                msg_venda.color = ft.Colors.RED
                page.update()
                return

            nova_qtd = marca_info["quantidade"] - quantidade
            atualizar_quantidade_marca(marca_id, nova_qtd)
            adicionar_historico(marca_id, "saida", quantidade, "Venda rápida")

            msg_venda.value = f"✅ Venda registrada! - R$ {marca_info['preco_unitario'] * quantidade:.2f}"
            msg_venda.color = ft.Colors.GREEN
            qtd_venda.value = "1"
            atualizar_vendas()
            atualizar_marcas()
            page.update()
        except Exception as ex:
            msg_venda.value = f"❌ Erro: {str(ex)}"
            msg_venda.color = ft.Colors.RED
            page.update()

    def atualizar_vendas():
        vendas_lista.controls.clear()
        vendas = listar_vendas()

        if not vendas:
            vendas_lista.controls.append(
                ft.Text("Nenhuma venda registrada", color=ft.Colors.GREY_700)
            )
        else:
            for venda in vendas:
                vendas_lista.controls.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Column(
                                    [
                                        ft.Text(
                                            f"{venda['nome']} - {venda['marca']}",
                                            weight="bold",
                                        ),
                                        ft.Text(
                                            f"Cliente: {venda['cliente']}",
                                            size=11,
                                            color=ft.Colors.GREY_700,
                                        ),
                                        ft.Text(
                                            f"Data: {venda['data_cadastro']} | Qtd: {venda['quantidade']} un",
                                            size=10,
                                            color=ft.Colors.GREY_700,
                                        ),
                                        ft.Text(
                                            f"Subtotal: R$ {venda['subtotal']:.2f}",
                                            weight="bold",
                                            color=COR_PRIMARIA,
                                        ),
                                    ],
                                    spacing=3,
                                    expand=True,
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

        page.update()

    atualizar_vendas()

    tela = ft.Column(
        [
            ft.Text(
                "💰 Registro de Vendas", size=22, weight="bold", color=COR_PRIMARIA
            ),
            ft.Divider(),
            ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("Venda Rápida (sem cliente)", size=16, weight="bold"),
                            ft.Row([produto_dd, marca_dd, qtd_venda], wrap=True),
                            ft.ElevatedButton(
                                "💵 Registrar Venda",
                                on_click=registrar_venda_rapida,
                                color=ft.Colors.WHITE,
                                bgcolor=COR_PRIMARIA,
                                width=300,
                                height=50,
                            ),
                            msg_venda,
                        ],
                        spacing=10,
                    ),
                    padding=20,
                )
            ),
            ft.Divider(),
            ft.Text("Histórico de Vendas", size=18, weight="bold", color=COR_PRIMARIA),
            ft.Container(content=vendas_lista, expand=True, height=400),
        ],
        spacing=15,
        expand=True,
        scroll="auto",
    )

    return tela
