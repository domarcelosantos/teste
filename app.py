import os
import sqlite3
from flask import Flask, render_template, request
from datetime import date

base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, 'templates')
# Caminho para o arquivo do banco de dados
db_path = os.path.join(base_dir, 'consultas.db')

app = Flask(__name__, template_folder=template_dir)

# Função para criar o banco e a tabela de histórico
def init_db():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_nasc TEXT,
            idade_texto TEXT,
            signo TEXT,
            data_consulta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def descobrir_signo(dia, mes):
    signos = [
        (20, "Capricórnio"), (18, "Aquário"), (20, "Peixes"), (20, "Áries"),
        (20, "Touro"), (20, "Gêmeos"), (22, "Câncer"), (22, "Leão"),
        (22, "Virgem"), (22, "Libra"), (21, "Escorpião"), (21, "Sagitário")
    ]
    return signos[mes % 12][1] if dia > signos[mes-1][0] else signos[mes-1][1]

@app.route('/', methods=['GET', 'POST'])
def home():
    resultado = None
    if request.method == 'POST':
        data_nasc_str = request.form.get('nascimento')
        if data_nasc_str:
            ano, mes, dia = map(int, data_nasc_str.split('-'))
            nasc = date(ano, mes, dia)
            hoje = date.today()
            
            # Cálculo simplificado
            anos = hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
            signo = descobrir_signo(dia, mes)
            idade_texto = f"{anos} anos"
            
            resultado = {"anos": anos, "signo": signo}

            # --- SALVANDO NO BANCO DE DADOS ---
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute('INSERT INTO historico (data_nasc, idade_texto, signo) VALUES (?, ?, ?)', 
                           (data_nasc_str, idade_texto, signo))
            conn.commit()
            conn.close()
            # ----------------------------------

    # Busca as últimas 5 consultas para mostrar na tela
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT data_nasc, idade_texto, signo FROM historico ORDER BY id DESC LIMIT 5')
    historico = cursor.fetchall()
    conn.close()
            
    return render_template('index.html', resultado=resultado, historico=historico)

if __name__ == '__main__':
    app.run(debug=True)