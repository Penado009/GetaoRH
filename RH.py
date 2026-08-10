import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import mysql.connector


def _tem_icone(texto):
    if not texto:
        return False

    if any(caractere in texto for caractere in "🟢🔴🟡🟠🔵🟣🟤⚪⚫"):
        return False

    for caractere in texto:
        codigo = ord(caractere)
        if (0x1F300 <= codigo <= 0x1FAFF) or (0x2600 <= codigo <= 0x27BF) or codigo == 0xFE0F:
            return True

    return False


def _texto_tem_conteudo(texto):
    sem_icone = []

    for caractere in texto:
        codigo = ord(caractere)
        if caractere.isspace():
            continue
        if (0x1F300 <= codigo <= 0x1FAFF) or (0x2600 <= codigo <= 0x27BF) or codigo == 0xFE0F:
            continue
        sem_icone.append(caractere)

    return bool("".join(sem_icone).strip())


def _aplicar_cor_icone(widget_cls):
    init_original = widget_cls.__init__

    def init_patched(self, *args, **kwargs):
        texto = kwargs.get("text")

        if texto is not None and _tem_icone(texto) and "text_color" not in kwargs:
            kwargs["text_color"] = "white" if _texto_tem_conteudo(texto) else "black"

        return init_original(self, *args, **kwargs)

    widget_cls.__init__ = init_patched


_aplicar_cor_icone(ctk.CTkLabel)
_aplicar_cor_icone(ctk.CTkButton)

from database import conectar
from telas.inteligencia import InteligenciaArtificial


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ==========================================================
# SISTEMA PRINCIPAL
# ==========================================================

class SistemaRH(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title(
            "Sistema de Gestão de Recursos Humanos"
        )

        self.geometry(
            "1350x800"
        )

        self.minsize(
            1150,
            700
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_sistema
        )

        self.criar_interface()


    # ======================================================
    # INTERFACE PRINCIPAL
    # ======================================================

    def criar_interface(self):

        # ==================================================
        # SIDEBAR
        # ==================================================

        self.sidebar = ctk.CTkFrame(
            self,
            width=240,
            corner_radius=0,
            fg_color="#111827"
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)


        # ==================================================
        # LOGO
        # ==================================================

        ctk.CTkLabel(
            self.sidebar,
            text="RH",
            font=("Segoe UI", 36, "bold"),
            text_color="white"
        ).pack(
            pady=(30, 5)
        )


        ctk.CTkLabel(
            self.sidebar,
            text="Gestão de Recursos Humanos",
            font=("Segoe UI", 12),
            text_color="#F6F7F7"
        ).pack(
            pady=(0, 25)
        )


        # ==================================================
        # MENU
        # ==================================================

        botoes = [

            ("🏠  Dashboard", self.dashboard),

            ("👥  Funcionários", self.funcionarios),

            ("🏢  Departamentos", self.departamentos),

            ("💼  Cargos", self.cargos),

            ("🕒  Assiduidade", self.assiduidade),

            ("🏖️  Férias", self.ferias),

            ("💰  Folha de Pagamento", self.folha),

            ("📄  Contratos", self.contratos),

            ("📊  Avaliações", self.avaliacoes),

            ("📑  Relatórios", self.relatorios),

            ("🤖  Inteligência Artificial", self.inteligencia)

        ]


        for texto, comando in botoes:

            ctk.CTkButton(
                self.sidebar,
                text=texto,
                command=comando,
                height=42,
                corner_radius=8,
                anchor="w",
                fg_color="transparent",
                hover_color="#21559E",
                text_color="#F9FAFB"
            ).pack(
                fill="x",
                padx=15,
                pady=3
            )


        # ==================================================
        # SAIR
        # ==================================================

        ctk.CTkButton(
            self.sidebar,
            text="🚪  Sair",
            command=self.fechar_sistema,
            height=42,
            corner_radius=8,
            fg_color="#DC2626",
            hover_color="#B91C1C"
        ).pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=20
        )


        # ==================================================
        # CONTEÚDO
        # ==================================================

        self.conteudo = ctk.CTkScrollableFrame(
            self,
            corner_radius=0,
            fg_color="#F5F6FA"
        )

        self.conteudo.pack(
            side="right",
            fill="both",
            expand=True
        )


        # ==================================================
        # ABRIR DASHBOARD
        # ==================================================

        self.dashboard()


    # ======================================================
    # LIMPAR CONTEÚDO
    # ======================================================

    def limpar_conteudo(self):

        for widget in self.conteudo.winfo_children():

            widget.destroy()


    # ======================================================
    # DASHBOARD
    # ======================================================

    def dashboard(self):

        self.limpar_conteudo()

        # IMPORTANTE:
        # dados é criado ANTES de ser utilizado.
        dados = self.obter_dados_dashboard()


        # ==================================================
        # CABEÇALHO
        # ==================================================

        cabecalho = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        cabecalho.pack(
            fill="x",
            padx=25,
            pady=(25, 10)
        )


        ctk.CTkLabel(
            cabecalho,
            text="Dashboard",
            font=("Segoe UI", 30, "bold"),
            text_color="#1A2330"
        ).pack(
            side="left"
        )


        ctk.CTkButton(
            cabecalho,
            text="🔄 Atualizar",
            width=140,
            height=38,
            command=self.dashboard
        ).pack(
            side="right"
        )


        ctk.CTkLabel(
            self.conteudo,
            text=(
                "Visão geral do Sistema de Gestão de Recursos Humanos"
            ),
            font=("Segoe UI", 13),
            text_color="#000307"
        ).pack(
            anchor="w",
            padx=30,
            pady=(0, 20)
        )


        # ==================================================
        # CARDS
        # ==================================================

        cards = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        cards.pack(
            fill="x",
            padx=20
        )


        self.criar_card(
            cards,
            "👥",
            "Funcionários Ativos",
            dados["funcionarios"]
        )


        self.criar_card(
            cards,
            "🏢",
            "Departamentos",
            dados["departamentos"]
        )


        self.criar_card(
            cards,
            "💼",
            "Cargos",
            dados["cargos"]
        )


        self.criar_card(
            cards,
            "📄",
            "Contratos Ativos",
            dados["contratos"]
        )


        self.criar_card(
            cards,
            "🏖️",
            "Funcionários de Férias",
            dados["funcionarios_ferias"]
        )


        # ==================================================
        # FUNCIONÁRIOS
        # ==================================================

        linha1 = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        linha1.pack(
            fill="x",
            padx=20,
            pady=15
        )


        self.criar_painel(
            linha1,
            "👥 Funcionários",
            [
                ("Masculino", dados["masculino"]),
                ("Feminino", dados["feminino"]),
                ("Outro", dados["outro"]),
                ("Total", dados["funcionarios"])
            ]
        )


        self.criar_painel(
            linha1,
            "📌 Estado dos Funcionários",
            [
                ("Ativos", dados["ativos"]),
                ("Férias", dados["ferias_func"]),
                ("Afastados", dados["afastados"]),
                ("Inativos", dados["inativos"])
            ]
        )


        # ==================================================
        # ASSIDUIDADE
        # ==================================================

        linha2 = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        linha2.pack(
            fill="x",
            padx=20,
            pady=5
        )


        self.criar_painel(
            linha2,
            "🕒 Assiduidade — Hoje",
            [
                ("Presenças", dados["presencas"]),
                ("Faltas", dados["faltas"]),
                ("Atrasos", dados["atrasos"]),
                ("Folgas", dados["folgas"]),
                ("Férias", dados["ferias_hoje"])
            ]
        )


        self.criar_painel(
            linha2,
            "🏖️ Férias",
            [
                ("Solicitadas", dados["ferias_solicitadas"]),
                ("Aprovadas", dados["ferias_aprovadas"]),
                ("Rejeitadas", dados["ferias_rejeitadas"]),
                ("Concluídas", dados["ferias_concluidas"])
            ]
        )


        # ==================================================
        # CONTRATOS
        # ==================================================

        linha3 = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        linha3.pack(
            fill="x",
            padx=20,
            pady=15
        )


        self.criar_painel(
            linha3,
            "📄 Tipos de Contrato",
            [
                ("Efetivos", dados["contrato_efetivo"]),
                ("Termo Certo", dados["contrato_termo"]),
                ("Temporários", dados["contrato_temporario"]),
                ("Estágio", dados["contrato_estagio"]),
                (
                    "Prestação de Serviços",
                    dados["contrato_prestacao"]
                )
            ]
        )


        self.criar_painel(
            linha3,
            "📊 Avaliações",
            [
                ("Pendentes", dados["avaliacoes_pendentes"]),
                ("Concluídas", dados["avaliacoes_concluidas"]),
                ("Nota média", dados["nota_media"])
            ]
        )


        # ==================================================
        # FOLHA
        # ==================================================

        folha = ctk.CTkFrame(
            self.conteudo,
            fg_color="white",
            corner_radius=12
        )

        folha.pack(
            fill="x",
            padx=25,
            pady=(5, 20)
        )


        ctk.CTkLabel(
            folha,
            text="💰 Folha de Pagamento",
            font=("Segoe UI", 20, "bold"),
            text_color="#1F2937"
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 3)
        )


        mes_atual = datetime.now().strftime("%m/%Y")


        ctk.CTkLabel(
            folha,
            text=f"Resumo da folha — {mes_atual}",
            font=("Segoe UI", 12),
            text_color="#6B7280"
        ).pack(
            anchor="w",
            padx=20
        )


        folha_grid = ctk.CTkFrame(
            folha,
            fg_color="transparent"
        )

        folha_grid.pack(
            fill="x",
            padx=15,
            pady=15
        )


        self.criar_item_folha(
            folha_grid,
            "Salário Base",
            self.formatar_moeda(
                dados["folha_base"]
            )
        )


        self.criar_item_folha(
            folha_grid,
            "Subsídios",
            self.formatar_moeda(
                dados["folha_subsidios"]
            )
        )


        self.criar_item_folha(
            folha_grid,
            "Bónus",
            self.formatar_moeda(
                dados["folha_bonus"]
            )
        )


        self.criar_item_folha(
            folha_grid,
            "Descontos",
            self.formatar_moeda(
                dados["folha_descontos"]
            )
        )


        self.criar_item_folha(
            folha_grid,
            "Salário Líquido",
            self.formatar_moeda(
                dados["folha_total"]
            )
        )


        self.criar_item_folha(
            folha_grid,
            "Pendentes",
            dados["folha_pendentes"]
        )


        self.criar_item_folha(
            folha_grid,
            "Processadas",
            dados["folha_processadas"]
        )


        self.criar_item_folha(
            folha_grid,
            "Pagas",
            dados["folha_pagas"]
        )


        # ==================================================
        # RODAPÉ
        # ==================================================

        ctk.CTkLabel(
            self.conteudo,
            text=(
                "Última atualização: "
                + datetime.now().strftime(
                    "%d/%m/%Y %H:%M:%S"
                )
            ),
            font=("Segoe UI", 11),
            text_color="#9CA3AF"
        ).pack(
            anchor="e",
            padx=30,
            pady=(0, 25)
        )


    # ======================================================
    # DADOS DO DASHBOARD
    # ======================================================

    def obter_dados_dashboard(self):

        dados = {

            "funcionarios": 0,
            "departamentos": 0,
            "cargos": 0,
            "contratos": 0,

            "funcionarios_ferias": 0,

            "masculino": 0,
            "feminino": 0,
            "outro": 0,

            "ativos": 0,
            "ferias_func": 0,
            "afastados": 0,
            "inativos": 0,

            "presencas": 0,
            "faltas": 0,
            "atrasos": 0,
            "folgas": 0,
            "ferias_hoje": 0,

            "ferias_solicitadas": 0,
            "ferias_aprovadas": 0,
            "ferias_rejeitadas": 0,
            "ferias_concluidas": 0,

            "contrato_efetivo": 0,
            "contrato_termo": 0,
            "contrato_temporario": 0,
            "contrato_estagio": 0,
            "contrato_prestacao": 0,

            "avaliacoes_pendentes": 0,
            "avaliacoes_concluidas": 0,
            "nota_media": 0,

            "folha_base": 0,
            "folha_subsidios": 0,
            "folha_bonus": 0,
            "folha_descontos": 0,
            "folha_total": 0,

            "folha_pendentes": 0,
            "folha_processadas": 0,
            "folha_pagas": 0
        }


        conexao = None
        cursor = None


        try:

            conexao = conectar()


            if conexao is None:

                print(
                    "Não foi possível conectar ao banco de dados."
                )

                return dados


            cursor = conexao.cursor()


            # ==================================================
            # FUNCIONÁRIOS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM funcionarios
                    WHERE estado <> 'Inativo'
                """)

                resultado = cursor.fetchone()

                if resultado:

                    dados["funcionarios"] = (
                        resultado[0] or 0
                    )

            except mysql.connector.Error as erro:

                print(
                    "Erro funcionários:",
                    erro
                )


            # ==================================================
            # SEXO
            # ==================================================

            try:

                cursor.execute("""
                    SELECT sexo, COUNT(*)
                    FROM funcionarios
                    GROUP BY sexo
                """)

                for sexo, quantidade in cursor.fetchall():

                    if sexo == "Masculino":

                        dados["masculino"] = quantidade

                    elif sexo == "Feminino":

                        dados["feminino"] = quantidade

                    elif sexo == "Outro":

                        dados["outro"] = quantidade

            except mysql.connector.Error as erro:

                print(
                    "Erro sexo:",
                    erro
                )


            # ==================================================
            # ESTADO DOS FUNCIONÁRIOS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT estado, COUNT(*)
                    FROM funcionarios
                    GROUP BY estado
                """)

                for estado, quantidade in cursor.fetchall():

                    if estado == "Ativo":

                        dados["ativos"] = quantidade

                    elif estado in (
                        "Ferias",
                        "Férias"
                    ):

                        dados["ferias_func"] = quantidade

                    elif estado == "Afastado":

                        dados["afastados"] = quantidade

                    elif estado == "Inativo":

                        dados["inativos"] = quantidade

                dados["funcionarios_ferias"] = (
                    dados["ferias_func"]
                )

            except mysql.connector.Error as erro:

                print(
                    "Erro estado funcionários:",
                    erro
                )


            # ==================================================
            # DEPARTAMENTOS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM departamentos
                    WHERE ativo = TRUE
                """)

                resultado = cursor.fetchone()

                if resultado:

                    dados["departamentos"] = (
                        resultado[0] or 0
                    )

            except mysql.connector.Error as erro:

                print(
                    "Erro departamentos:",
                    erro
                )


            # ==================================================
            # CARGOS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM cargos
                    WHERE ativo = TRUE
                """)

                resultado = cursor.fetchone()

                if resultado:

                    dados["cargos"] = (
                        resultado[0] or 0
                    )

            except mysql.connector.Error as erro:

                print(
                    "Erro cargos:",
                    erro
                )


            # ==================================================
            # CONTRATOS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM contratos
                    WHERE estado = 'Ativo'
                """)

                resultado = cursor.fetchone()

                if resultado:

                    dados["contratos"] = (
                        resultado[0] or 0
                    )

            except mysql.connector.Error as erro:

                print(
                    "Erro contratos:",
                    erro
                )


            # ==================================================
            # TIPOS DE CONTRATO
            # ==================================================

            try:

                cursor.execute("""
                    SELECT tipo, COUNT(*)
                    FROM contratos
                    WHERE estado = 'Ativo'
                    GROUP BY tipo
                """)

                for tipo, quantidade in cursor.fetchall():

                    tipo_normalizado = str(
                        tipo
                    ).strip().lower()

                    if tipo_normalizado == "efetivo":

                        dados["contrato_efetivo"] = quantidade

                    elif tipo_normalizado in (
                        "termo certo",
                        "termo_certo"
                    ):

                        dados["contrato_termo"] = quantidade

                    elif tipo_normalizado in (
                        "temporario",
                        "temporário"
                    ):

                        dados["contrato_temporario"] = quantidade

                    elif tipo_normalizado in (
                        "estagio",
                        "estágio"
                    ):

                        dados["contrato_estagio"] = quantidade

                    elif tipo_normalizado in (
                        "prestacao de servicos",
                        "prestação de serviços",
                        "prestacao_servicos"
                    ):

                        dados["contrato_prestacao"] = quantidade

            except mysql.connector.Error as erro:

                print(
                    "Erro tipos contrato:",
                    erro
                )


            # ==================================================
            # ASSIDUIDADE
            # ==================================================

            try:

                cursor.execute("""
                    SELECT estado, COUNT(*)
                    FROM assiduidade
                    WHERE data = CURDATE()
                    GROUP BY estado
                """)

                for estado, quantidade in cursor.fetchall():

                    if estado == "Presente":

                        dados["presencas"] = quantidade

                    elif estado == "Falta":

                        dados["faltas"] = quantidade

                    elif estado == "Atraso":

                        dados["atrasos"] = quantidade

                    elif estado == "Folga":

                        dados["folgas"] = quantidade

                    elif estado in (
                        "Ferias",
                        "Férias"
                    ):

                        dados["ferias_hoje"] = quantidade

            except mysql.connector.Error as erro:

                print(
                    "Erro assiduidade:",
                    erro
                )


            # ==================================================
            # FÉRIAS
            # ==================================================

            try:

                cursor.execute("""
                    SELECT estado, COUNT(*)
                    FROM ferias
                    GROUP BY estado
                """)

                for estado, quantidade in cursor.fetchall():

                    estado_normalizado = str(
                        estado
                    ).strip().lower()

                    if estado_normalizado == "solicitada":

                        dados["ferias_solicitadas"] = quantidade

                    elif estado_normalizado == "aprovada":

                        dados["ferias_aprovadas"] = quantidade

                    elif estado_normalizado == "rejeitada":

                        dados["ferias_rejeitadas"] = quantidade

                    elif estado_normalizado in (
                        "concluida",
                        "concluída"
                    ):

                        dados["ferias_concluidas"] = quantidade

            except mysql.connector.Error as erro:

                print(
                    "Erro férias:",
                    erro
                )


            # ==================================================
            # AVALIAÇÕES
            # ==================================================

            try:

                cursor.execute("""
                    SELECT estado, COUNT(*)
                    FROM avaliacoes
                    GROUP BY estado
                """)

                for estado, quantidade in cursor.fetchall():

                    estado_normalizado = str(
                        estado
                    ).strip().lower()

                    if estado_normalizado == "pendente":

                        dados[
                            "avaliacoes_pendentes"
                        ] = quantidade

                    elif estado_normalizado in (
                        "concluida",
                        "concluída"
                    ):

                        dados[
                            "avaliacoes_concluidas"
                        ] = quantidade


                cursor.execute("""
                    SELECT AVG(nota)
                    FROM avaliacoes
                    WHERE nota IS NOT NULL
                """)

                resultado = cursor.fetchone()

                if resultado and resultado[0] is not None:

                    dados["nota_media"] = round(
                        float(resultado[0]),
                        2
                    )

            except mysql.connector.Error as erro:

                print(
                    "Tabela avaliações indisponível:",
                    erro
                )


            # ==================================================
            # FOLHA DE PAGAMENTO
            # ==================================================

            mes = datetime.now().month
            ano = datetime.now().year


            try:

                cursor.execute("""
                    SELECT
                        COALESCE(SUM(salario_base), 0),
                        COALESCE(SUM(subsidios), 0),
                        COALESCE(SUM(bonus), 0),
                        COALESCE(SUM(descontos), 0),
                        COALESCE(SUM(salario_liquido), 0)
                    FROM folha_pagamento
                    WHERE mes = %s
                    AND ano = %s
                """, (
                    mes,
                    ano
                ))


                resultado = cursor.fetchone()


                if resultado:

                    dados["folha_base"] = float(
                        resultado[0] or 0
                    )

                    dados["folha_subsidios"] = float(
                        resultado[1] or 0
                    )

                    dados["folha_bonus"] = float(
                        resultado[2] or 0
                    )

                    dados["folha_descontos"] = float(
                        resultado[3] or 0
                    )

                    dados["folha_total"] = float(
                        resultado[4] or 0
                    )


                # ==============================================
                # ESTADO DA FOLHA
                # ==============================================

                cursor.execute("""
                    SELECT estado, COUNT(*)
                    FROM folha_pagamento
                    WHERE mes = %s
                    AND ano = %s
                    GROUP BY estado
                """, (
                    mes,
                    ano
                ))


                for estado, quantidade in cursor.fetchall():

                    estado_normalizado = str(
                        estado
                    ).strip().lower()


                    if estado_normalizado == "pendente":

                        dados[
                            "folha_pendentes"
                        ] = quantidade


                    elif estado_normalizado == "processada":

                        dados[
                            "folha_processadas"
                        ] = quantidade


                    elif estado_normalizado == "paga":

                        dados[
                            "folha_pagas"
                        ] = quantidade

            except mysql.connector.Error as erro:

                print(
                    "Tabela folha indisponível:",
                    erro
                )


        except mysql.connector.Error as erro:

            print(
                "ERRO NAS ESTATÍSTICAS:",
                erro
            )


        except Exception as erro:

            print(
                "ERRO GERAL NO DASHBOARD:",
                erro
            )


        finally:

            if cursor is not None:

                try:

                    cursor.close()

                except Exception:

                    pass


            if conexao is not None:

                try:

                    conexao.close()

                except Exception:

                    pass


        return dados


    # ======================================================
    # CARD
    # ======================================================

    def criar_card(
        self,
        parent,
        icone,
        titulo,
        valor
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=12,
            height=130
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        card.pack_propagate(False)


        ctk.CTkLabel(
            card,
            text=icone,
            font=("Segoe UI Emoji", 27)
        ).pack(
            pady=(15, 3)
        )


        ctk.CTkLabel(
            card,
            text=titulo,
            font=("Segoe UI", 12),
            text_color="#6B7280"
        ).pack()


        ctk.CTkLabel(
            card,
            text=str(valor),
            font=("Segoe UI", 23, "bold"),
            text_color="#1F2937"
        ).pack(
            pady=5
        )


    # ======================================================
    # PAINEL
    # ======================================================

    def criar_painel(
        self,
        parent,
        titulo,
        itens
    ):

        painel = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=12
        )

        painel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )


        ctk.CTkLabel(
            painel,
            text=titulo,
            font=("Segoe UI", 17, "bold"),
            text_color="#1F2937"
        ).pack(
            anchor="w",
            padx=18,
            pady=(15, 10)
        )


        for nome, valor in itens:

            linha = ctk.CTkFrame(
                painel,
                fg_color="transparent"
            )

            linha.pack(
                fill="x",
                padx=18,
                pady=4
            )


            ctk.CTkLabel(
                linha,
                text=nome,
                font=("Segoe UI", 12),
                text_color="#6B7280"
            ).pack(
                side="left"
            )


            ctk.CTkLabel(
                linha,
                text=str(valor),
                font=("Segoe UI", 13, "bold"),
                text_color="#1F2937"
            ).pack(
                side="right"
            )


    # ======================================================
    # ITEM FOLHA
    # ======================================================

    def criar_item_folha(
        self,
        parent,
        titulo,
        valor
    ):

        item = ctk.CTkFrame(
            parent,
            fg_color="#F5F6FA",
            corner_radius=10
        )

        item.pack(
            side="left",
            fill="both",
            expand=True,
            padx=4
        )


        ctk.CTkLabel(
            item,
            text=titulo,
            font=("Segoe UI", 10),
            text_color="#6B7280"
        ).pack(
            pady=(10, 2)
        )


        ctk.CTkLabel(
            item,
            text=str(valor),
            font=("Segoe UI", 15, "bold"),
            text_color="#1F2937"
        ).pack(
            pady=(0, 10)
        )


    # ======================================================
    # MOEDA
    # ======================================================

    def formatar_moeda(
        self,
        valor
    ):

        try:

            valor = float(valor)

            return (
                f"{valor:,.2f}"
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
                + " Kz"
            )

        except Exception:

            return "0,00 Kz"


    # ======================================================
    # ABRIR MÓDULO
    # ======================================================

    def abrir_tela(
        self,
        modulo,
        classe,
        nome
    ):

        self.limpar_conteudo()


        try:

            import importlib


            modulo_python = importlib.import_module(
                modulo
            )


            classe_tela = getattr(
                modulo_python,
                classe
            )


            tela = classe_tela(
                self.conteudo
            )


            tela.pack(
                fill="both",
                expand=True
            )


        except ModuleNotFoundError as erro:

            messagebox.showerror(
                "Módulo não encontrado",
                (
                    f"Não foi possível abrir {nome}.\n\n"
                    f"Verifique se o ficheiro existe:\n"
                    f"{modulo.replace('.', '/')}.py\n\n"
                    f"Detalhes:\n{erro}"
                )
            )

            self.dashboard()


        except AttributeError as erro:

            messagebox.showerror(
                "Classe não encontrada",
                (
                    f"O módulo {modulo} foi encontrado, "
                    f"mas a classe {classe} não existe.\n\n"
                    f"Detalhes:\n{erro}"
                )
            )

            self.dashboard()


        except Exception as erro:

            messagebox.showerror(
                "Erro ao abrir módulo",
                (
                    f"Não foi possível abrir {nome}.\n\n"
                    f"Erro:\n{erro}"
                )
            )

            self.dashboard()


    # ======================================================
    # FUNCIONÁRIOS
    # ======================================================

    def funcionarios(self):

        self.abrir_tela(
            "telas.funcionarios",
            "Funcionarios",
            "Funcionários"
        )


    # ======================================================
    # DEPARTAMENTOS
    # ======================================================

    def departamentos(self):

        self.abrir_tela(
            "telas.departamentos",
            "Departamentos",
            "Departamentos"
        )


    # ======================================================
    # CARGOS
    # ======================================================

    def cargos(self):

        self.abrir_tela(
            "telas.cargos",
            "Cargos",
            "Cargos"
        )


    # ======================================================
    # ASSIDUIDADE
    # ======================================================

    def assiduidade(self):

        self.abrir_tela(
            "telas.assiduidade",
            "Assiduidade",
            "Assiduidade"
        )


    # ======================================================
    # FÉRIAS
    # ======================================================

    def ferias(self):

        self.abrir_tela(
            "telas.ferias",
            "Ferias",
            "Férias"
        )


    # ======================================================
    # FOLHA
    # ======================================================

    def folha(self):

        self.abrir_tela(
            "telas.folha",
            "FolhaPagamento",
            "Folha de Pagamento"
        )


    # ======================================================
    # CONTRATOS
    # ======================================================

    def contratos(self):

        self.abrir_tela(
            "telas.contratos",
            "Contratos",
            "Contratos"
        )


    # ======================================================
    # AVALIAÇÕES
    # ======================================================

    def avaliacoes(self):

        self.abrir_tela(
            "telas.avaliacoes",
            "Avaliacoes",
            "Avaliações"
        )


    # ======================================================
    # RELATÓRIOS
    # ======================================================

    def relatorios(self):

        self.abrir_tela(
            "telas.relatorios",
            "Relatorios",
            "Relatórios"
        )


    # ======================================================
    # INTELIGÊNCIA ARTIFICIAL
    # ======================================================

    def inteligencia(self):

        self.abrir_tela(
            "telas.inteligencia",
            "InteligenciaArtificial",
            "Inteligência Artificial"
        )


    # ======================================================
    # SAIR
    # ======================================================

    def fechar_sistema(self):

        resposta = messagebox.askyesno(
            "Sair",
            (
                "Deseja realmente sair do "
                "Sistema de Gestão de Recursos Humanos?"
            )
        )


        if resposta:

            self.destroy()


# ==========================================================
# EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    print("=" * 42)
    print(" SISTEMA DE GESTÃO DE RECURSOS HUMANOS")
    print("=" * 42)
    print("Iniciando sistema...")
    print()
    print("1. Criando aplicação...")


    try:

        app = SistemaRH()

        print("2. Interface criada.")
        print("3. Sistema iniciado.")
        print()


        app.mainloop()


    except Exception as erro:

        print()
        print("=" * 42)
        print("ERRO AO INICIAR O SISTEMA")
        print("=" * 42)
        print()
        print(type(erro).__name__)
        print(erro)
        print()


        try:

            messagebox.showerror(
                "Erro ao iniciar",
                (
                    "O Sistema de Gestão de Recursos Humanos "
                    "não conseguiu iniciar.\n\n"
                    f"{type(erro).__name__}: {erro}"
                )
            )

        except Exception:

            pass