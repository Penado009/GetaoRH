import mysql.connector


# ==========================================================
# CONFIGURAÇÃO DO BANCO DE DADOS
# ==========================================================

DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "rh2"


# ==========================================================
# CONEXÃO
# ==========================================================

def conectar():
    try:
        conexao = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            use_pure=True,
            charset="utf8mb4"
        )

        return conexao

    except mysql.connector.Error as erro:
        print("ERRO AO CONECTAR AO BANCO:")
        print(erro)
        return None


# ==========================================================
# CRIAÇÃO DAS TABELAS
# ==========================================================

def criar_tabelas():

    conexao = conectar()

    if not conexao:
        return False

    cursor = conexao.cursor()

    try:

        # ==================================================
        # DEPARTAMENTOS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departamentos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL UNIQUE,
                descricao VARCHAR(255),
                ativo BOOLEAN DEFAULT TRUE,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ==================================================
        # CARGOS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cargos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                descricao VARCHAR(255),
                salario_base DECIMAL(12,2) DEFAULT 0.00,
                ativo BOOLEAN DEFAULT TRUE,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ==================================================
        # FUNCIONÁRIOS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS funcionarios (
                id INT AUTO_INCREMENT PRIMARY KEY,

                nome VARCHAR(150) NOT NULL,

                bi VARCHAR(50) UNIQUE,

                sexo ENUM(
                    'Masculino',
                    'Feminino',
                    'Outro'
                ),

                data_nascimento DATE,

                telefone VARCHAR(30),

                email VARCHAR(120),

                endereco VARCHAR(255),

                cidade VARCHAR(100),

                departamento_id INT,

                cargo_id INT,

                data_admissao DATE NOT NULL,

                salario DECIMAL(12,2) DEFAULT 0.00,

                estado ENUM(
                    'Ativo',
                    'Ferias',
                    'Afastado',
                    'Inativo'
                ) DEFAULT 'Ativo',

                foto VARCHAR(255),

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ON UPDATE CURRENT_TIMESTAMP,

                FOREIGN KEY (departamento_id)
                    REFERENCES departamentos(id)
                    ON DELETE SET NULL,

                FOREIGN KEY (cargo_id)
                    REFERENCES cargos(id)
                    ON DELETE SET NULL
            )
        """)

        # ==================================================
        # CONTRATOS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contratos (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                tipo ENUM(
                    'Efetivo',
                    'Termo Certo',
                    'Temporario',
                    'Estagio',
                    'Prestacao de Servicos'
                ) NOT NULL,

                data_inicio DATE NOT NULL,

                data_fim DATE,

                salario DECIMAL(12,2) DEFAULT 0.00,

                observacoes TEXT,

                estado ENUM(
                    'Ativo',
                    'Encerrado',
                    'Suspenso'
                ) DEFAULT 'Ativo',

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # ASSIDUIDADE
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assiduidade (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                data DATE NOT NULL,

                hora_entrada TIME,

                hora_saida TIME,

                horas_trabalhadas DECIMAL(5,2),

                estado ENUM(
                    'Presente',
                    'Falta',
                    'Atraso',
                    'Folga',
                    'Ferias',
                    'Feriado'
                ) DEFAULT 'Presente',

                observacoes VARCHAR(255),

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                UNIQUE (
                    funcionario_id,
                    data
                ),

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # FALTAS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS faltas (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                data_inicio DATE NOT NULL,

                data_fim DATE,

                tipo ENUM(
                    'Justificada',
                    'Injustificada',
                    'Doenca',
                    'Outro'
                ) DEFAULT 'Justificada',

                motivo VARCHAR(255),

                documento VARCHAR(255),

                estado ENUM(
                    'Pendente',
                    'Aprovada',
                    'Rejeitada'
                ) DEFAULT 'Pendente',

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # FÉRIAS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ferias (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                data_inicio DATE NOT NULL,

                data_fim DATE NOT NULL,

                dias INT NOT NULL,

                estado ENUM(
                    'Solicitada',
                    'Aprovada',
                    'Rejeitada',
                    'Concluida'
                ) DEFAULT 'Solicitada',

                observacoes VARCHAR(255),

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # SALÁRIOS
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS salarios (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                salario_base DECIMAL(12,2) DEFAULT 0.00,

                subsidio_alimentacao DECIMAL(12,2) DEFAULT 0.00,

                subsidio_transporte DECIMAL(12,2) DEFAULT 0.00,

                bonus DECIMAL(12,2) DEFAULT 0.00,

                descontos DECIMAL(12,2) DEFAULT 0.00,

                salario_liquido DECIMAL(12,2) DEFAULT 0.00,

                data_inicio DATE NOT NULL,

                data_fim DATE,

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # FOLHA DE PAGAMENTO
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS folha_pagamento (
                id INT AUTO_INCREMENT PRIMARY KEY,

                funcionario_id INT NOT NULL,

                mes INT NOT NULL,

                ano INT NOT NULL,

                salario_base DECIMAL(12,2) DEFAULT 0.00,

                subsidios DECIMAL(12,2) DEFAULT 0.00,

                bonus DECIMAL(12,2) DEFAULT 0.00,

                descontos DECIMAL(12,2) DEFAULT 0.00,

                salario_liquido DECIMAL(12,2) DEFAULT 0.00,

                estado ENUM(
                    'Pendente',
                    'Processada',
                    'Paga'
                ) DEFAULT 'Pendente',

                data_pagamento DATE,

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                UNIQUE (
                    funcionario_id,
                    mes,
                    ano
                ),

                FOREIGN KEY (funcionario_id)
                    REFERENCES funcionarios(id)
                    ON DELETE CASCADE
            )
        """)

        # ==================================================
        # UTILIZADORES
        # ==================================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS utilizadores (
                id INT AUTO_INCREMENT PRIMARY KEY,

                nome VARCHAR(100) NOT NULL,

                email VARCHAR(120) NOT NULL UNIQUE,

                senha VARCHAR(255) NOT NULL,

                perfil ENUM(
                    'Administrador',
                    'RH',
                    'Gestor'
                ) DEFAULT 'RH',

                ativo BOOLEAN DEFAULT TRUE,

                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conexao.commit()

        print()
        print("======================================")
        print("     TABELAS CRIADAS COM SUCESSO")
        print("======================================")
        print()
        print("✓ departamentos")
        print("✓ cargos")
        print("✓ funcionarios")
        print("✓ contratos")
        print("✓ assiduidade")
        print("✓ faltas")
        print("✓ ferias")
        print("✓ salarios")
        print("✓ folha_pagamento")
        print("✓ utilizadores")
        print()
        print("======================================")
        print("      BANCO RH CONFIGURADO")
        print("======================================")

        return True

    except mysql.connector.Error as erro:

        conexao.rollback()

        print()
        print("ERRO AO CRIAR AS TABELAS:")
        print(erro)

        return False

    finally:

        cursor.close()
        conexao.close()


# ==========================================================
# EXECUÇÃO DIRETA
# ==========================================================

if __name__ == "__main__":

    print("======================================")
    print("       SISTEMA DE GESTÃO DE RH")
    print("       CONFIGURAÇÃO DA BASE")
    print("======================================")

    print()
    print("1. A conectar ao MySQL...")

    conexao = conectar()

    if conexao:

        print("2. Conexão estabelecida.")
        conexao.close()

        print("3. A verificar/criar tabelas...")

        criar_tabelas()

    else:

        print()
        print("Não foi possível conectar ao banco.")