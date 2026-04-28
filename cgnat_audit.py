import json
import re
from collections import defaultdict
import pandas as pd

ARQUIVO_ENTRADA = "sample_input.json"
ARQUIVO_SAIDA = "sample_output.xlsx"

with open(ARQUIVO_ENTRADA, "r", encoding="utf-8") as f:
    data = json.load(f)

cgnat_ranges = []
portas_logs = []

def percorre(obj):
    if isinstance(obj, dict):

        if "IP CGNAT" in obj and "Range TCP" in obj:
            numeros = re.findall(r"\d+", obj["Range TCP"])
            if len(numeros) == 2:
                cgnat_ranges.append({
                    "ip_cgnat": obj["IP CGNAT"],
                    "range_txt": obj["Range TCP"],
                    "start": int(numeros[0]),
                    "end": int(numeros[1])
                })

        if "Porta" in obj:
            try:
                portas_logs.append(int(obj["Porta"]))
            except ValueError:
                pass

        for v in obj.values():
            percorre(v)

    elif isinstance(obj, list):
        for i in obj:
            percorre(i)

percorre(data)

resultado = defaultdict(int)

for porta in portas_logs:
    for bloco in cgnat_ranges:
        if bloco["start"] <= porta <= bloco["end"]:
            chave = (bloco["ip_cgnat"], bloco["range_txt"])
            resultado[chave] += 1
            break

linhas = []

for (ip_cgnat, range_txt), ocorrencias in sorted(resultado.items()):
    linhas.append({
        "IP CGNAT": ip_cgnat,
        "Range TCP": range_txt,
        "Ocorrências": ocorrencias
    })

df = pd.DataFrame(linhas)

df.to_excel(ARQUIVO_SAIDA, index=False)

print(f"Arquivo gerado com sucesso: {ARQUIVO_SAIDA}")
