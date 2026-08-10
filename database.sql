import mysql.connector

def conectar():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="",
        database="rh2",
        connection_timeout=5
    )

if __name__ == "__main__":

    print("A conectar ao banco RH2...")

    try:
        conexao = conectar()

        print("======================================")
        print(" CONEXÃO COM MYSQL ESTABELECIDA")
        print(" BANCO: RH")
        print("======================================")

        conexao.close()

    except mysql.connector.Error as erro:
        print("ERRO AO CONECTAR:")
        print(erro)