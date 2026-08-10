import mysql.connector
from mysql.connector import Error

print("Teste 1 - iniciando")

try:
    conexao = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        connection_timeout=5
    )

    print("Teste 2 - CONECTADO!")

    if conexao.is_connected():
        print("Teste 3 - MySQL está conectado.")

    conexao.close()

except Error as erro:
    print("Teste 4 - ERRO MYSQL:")
    print(erro)

except Exception as erro:
    print("Teste 5 - ERRO GERAL:")
    print(erro)

print("Teste 6 - terminou")