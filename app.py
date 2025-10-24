from flask import Flask, render_template, jsonify, send_file
import pandas as pd
from dotenv import load_dotenv      # ✅ importa o dotenv
import os                           # ✅ para ler variáveis do sistema
from openai import OpenAI           # ✅ importa a API da OpenAI

# ✅ Carrega o arquivo .env
load_dotenv()

# ✅ Cria o cliente OpenAI com a chave da API
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/iot')
def iot():
    return render_template('iot.html')

@app.route('/insights')
def insights():
    df = pd.read_csv('data/iot_data.csv')
    medias = {
        "temperatura": round(df["temperatura"].mean(), 1),
        "energia": round(df["energia"].mean(), 1),
        "umidade": round(df["umidade"].mean(), 1),
        "ocupacao": round(df["ocupacao"].mean(), 1),
        "gas": round(df["gas"].mean(), 1),
        "fumaca": round(df["fumaca"].mean(), 1)
    }
    return render_template('insights.html', medias=medias)

import traceback
import openai as openai_module   # já tem o pacote instalado
# (já deve existir client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) no topo do arquivo)

def gerar_relatorio_local(resumo):
    """
    Geração local (fallback) — templates + regras simples.
    Mantém o texto legível e informativo sem custo.
    """
    partes = []

    temp_media = resumo["temperatura_media"]
    temp_max = resumo["temperatura_max"]

    # Temperatura
    if temp_media > 210:
        partes.append(f"A temperatura média de {temp_media}°C está acima do ideal. Recomenda-se verificar ajuste dos fornos e possíveis perdas térmicas.")
    elif temp_media < 180:
        partes.append(f"A temperatura média de {temp_media}°C está abaixo do esperado — pode indicar problema nos queimadores ou sensores.")
    else:
        partes.append(f"A temperatura média de {temp_media}°C está dentro da faixa esperada de operação.")

    # Pico
    partes.append(f"A maior temperatura registrada foi {temp_max}°C — confirme se esse pico é intencional (receita/fornos) ou um evento atípico.")

    # Energia
    energia = resumo["energia_total"]
    partes.append(f"O consumo total de energia no período analisado foi de {energia} kWh. Verifique horários de pico para otimização (ex.: equipamentos pesados durante a madrugada).")

    # Ocupação
    ocup = resumo["ocupacao_media"]
    if ocup > 90:
        partes.append(f"A ocupação média de {ocup}% sugere períodos de alta demanda — considere escalonar equipe ou estoque.")
    elif ocup < 40:
        partes.append(f"A ocupação média de {ocup}% indica baixa movimentação; avalie promoções ou ajuste de horários.")
    else:
        partes.append(f"A ocupação média de {ocup}% está dentro do esperado.")

    # Gás e fumaça
    gases = resumo["gases_detectados"]
    fuma = resumo["fumaca_detectada"]
    if gases > 0 or fuma > 0:
        partes.append(f"Foram detectados {gases} eventos de gás e {fuma} eventos de fumaça. Priorize verificação dos sensores e inspeção de segurança imediatamente.")
    else:
        partes.append("Nenhum vazamento de gás ou caso de fumaça foi registrado no período analisado.")

    # Recomendações finais
    partes.append("Recomendações gerais: revisar calendário de manutenção dos fornos, monitorar horários de pico de consumo elétrico e validar calibração dos sensores de gás/fumaça.")

    return " ".join(partes)


import traceback

# 🔹 Página de relatórios (só exibe o botão e o container)
@app.route('/relatorios')
def relatorios():
    return render_template('relatorios.html')


# 🔹 API para gerar o relatório (chamada pelo botão)
@app.route('/api/gerar_relatorio')
def api_gerar_relatorio():
    df = pd.read_csv('data/iot_data.csv')

    resumo = {
        "temperatura_media": round(df["temperatura"].mean(), 1),
        "temperatura_max": round(df["temperatura"].max(), 1),
        "energia_total": round(df["energia"].sum(), 1),
        "ocupacao_media": round(df["ocupacao"].mean(), 1),
        "gases_detectados": int((df["gas"] > 250).sum()),
        "fumaca_detectada": int((df["fumaca"] > 180).sum())
    }

    def gerar_relatorio_local(resumo):
        partes = []
        temp_media = resumo["temperatura_media"]
        temp_max = resumo["temperatura_max"]

        if temp_media > 210:
            partes.append(f"A temperatura média de {temp_media}°C está acima do ideal. Recomenda-se verificar os fornos.")
        elif temp_media < 180:
            partes.append(f"A temperatura média de {temp_media}°C está abaixo do esperado — possível problema nos queimadores.")
        else:
            partes.append(f"A temperatura média de {temp_media}°C está dentro da faixa esperada.")

        partes.append(f"A maior temperatura registrada foi {temp_max}°C.")

        energia = resumo["energia_total"]
        partes.append(f"O consumo total de energia foi de {energia} kWh, avalie horários de pico.")

        ocup = resumo["ocupacao_media"]
        if ocup > 90:
            partes.append(f"A ocupação média de {ocup}% sugere alta demanda — considere reforçar a equipe.")
        elif ocup < 40:
            partes.append(f"A ocupação média de {ocup}% indica baixa movimentação — avalie promoções.")
        else:
            partes.append(f"A ocupação média de {ocup}% está dentro do esperado.")

        gases = resumo["gases_detectados"]
        fuma = resumo["fumaca_detectada"]
        if gases > 0 or fuma > 0:
            partes.append(f"Foram detectados {gases} casos de gás e {fuma} de fumaça — realizar inspeção imediata.")
        else:
            partes.append("Nenhum vazamento de gás ou fumaça registrado.")

        partes.append("Recomenda-se revisar manutenção dos fornos e calibrar sensores.")

        return " ".join(partes)

    try:
        prompt = f"""
        Você é um analista técnico da Smart Bakery 4.0.
        Gere um relatório técnico sobre os seguintes dados:
        {resumo}
        Use linguagem profissional e inclua recomendações.
        """

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Você é um especialista em análise de dados IoT."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.7
        )
        texto_relatorio = response.choices[0].message.content.strip()

    except Exception as e:
        print("⚠️ Erro com OpenAI, usando relatório local:", e)
        texto_relatorio = gerar_relatorio_local(resumo)

    return jsonify({"relatorio": texto_relatorio})



@app.route('/download_csv')
def download_csv():
    return send_file('data/iot_data.csv', as_attachment=True)

@app.route('/historico')
def historico():
    return render_template('historico.html')

@app.route('/api/historico')
def api_historico():
    df = pd.read_csv('data/iot_data.csv')
    df = df.tail(100)
    return df.to_json(orient='records')

if __name__ == '__main__':
    app.run(debug=True)
