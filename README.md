# cgnat-audit

Ferramenta de auditoria CGNAT para ISPs. Correlaciona logs de acesso de um IP público com os blocos de portas TCP alocados por range CGNAT, identificando qual IP privado (usuário) originou cada conexão.

---

## Contexto

Em redes com CGNAT (*Carrier-Grade NAT*), múltiplos usuários compartilham um único IP público. Quando um evento de segurança ou solicitação judicial referencia esse IP público + porta TCP, é necessário cruzar o log com a tabela de alocação de portas do roteador de borda para identificar o usuário real.

Este script automatiza esse cruzamento.

---

## Como funciona

1. Lê o arquivo `sample_input.json`, que contém:
   - Logs de acesso com IP público, porta TCP e timestamp
   - Tabela de mapeamento CGNAT (IP privado → range de portas TCP alocado)
2. Percorre recursivamente o JSON identificando blocos de range CGNAT e entradas de log
3. Para cada porta de log, localiza o range CGNAT correspondente por interseção numérica
4. Agrega ocorrências por `(IP CGNAT, Range TCP)` e exporta para `.xlsx`

---

## Algoritmo de correlação

```
para cada porta em portas_logs:
    para cada bloco em cgnat_ranges:
        se bloco.start <= porta <= bloco.end:
            resultado[(ip_cgnat, range_txt)] += 1
            break
```

A travessia recursiva (`percorre`) suporta JSON profundamente aninhado — adaptado para output real de roteadores de borda que agrupam dados em múltiplos níveis.

---

## Estrutura do projeto

```
cgnat-audit/
├── cgnat_audit.py       # Script principal de correlação
├── sample_input.json    # Dataset sintético de entrada (ver nota abaixo)
├── sample_output.json   # Saída esperada para o dataset sintético
└── README.md
```

---

## Uso

```bash
pip install pandas openpyxl
python cgnat_audit.py
# Gera: sample_output.xlsx
```

Adapte as variáveis no topo do script conforme seu ambiente:

```python
ARQUIVO_ENTRADA = "sample_input.json"   # seu arquivo de auditoria
ARQUIVO_SAIDA   = "sample_output.xlsx"  # nome do relatório gerado
```

---

## Saída esperada (dados sintéticos)

| IP CGNAT        | Range TCP       | Ocorrências |
|-----------------|-----------------|-------------|
| 198.51.100.100  | 30000 – 31007   | 2           |
| 198.51.100.101  | 31008 – 32015   | 3           |
| 198.51.100.102  | 32016 – 33023   | 6           |
| 198.51.100.103  | 33024 – 34031   | 5           |
| 198.51.100.104  | 34032 – 35039   | 5           |
| 198.51.100.105  | 35040 – 36047   | 3           |
| 198.51.100.106  | 36048 – 37055   | 4           |
| 198.51.100.107  | 37056 – 38063   | 3           |
| 198.51.100.108  | 38064 – 39071   | 7           |
| 198.51.100.109  | 39072 – 40079   | 4           |
| 198.51.100.110  | 40080 – 41087   | 8           |
| 198.51.100.111  | 41088 – 42095   | **593**     |
| 198.51.100.112  | 42096 – 43103   | 7           |
| 198.51.100.113  | 43104 – 44111   | 3           |
| 198.51.100.114  | 44112 – 45119   | 4           |
| 198.51.100.115  | 45120 – 46127   | 5           |
| 198.51.100.116  | 46128 – 47135   | 2           |
| 198.51.100.117  | 47136 – 48143   | 6           |
| 198.51.100.118  | 48144 – 49151   | 4           |
| 198.51.100.119  | 49152 – 50159   | 7           |

O spike em `198.51.100.111` (593 ocorrências vs. média de ~4–7) é representativo do padrão encontrado em auditorias reais — um único usuário concentrando volume anômalo de conexões no mesmo IP público — e é o principal sinal que esse tipo de ferramenta busca identificar.

---

## Evoluções possíveis

O script atual resolve o cruzamento **porta → IP CGNAT**. Com integração ao sistema de gestão do ISP (IXCsoft, SGP, Virtueyes ou similar), seria possível estender para o fluxo completo:

**Identificação automática do assinante**
Com acesso à API ou banco do ERP, dado um `IP CGNAT` e um timestamp do log, o sistema consultaria qual contrato estava com aquele IP alocado naquele momento — retornando nome, CPF e endereço do assinante diretamente no relatório, sem etapa manual.

**Filtro de ocorrências por janela de tempo**
Os logs já possuem `Data/Hora (UTC)`. Cruzando com o histórico de alocação de IPs do ERP (lease history do DHCP/PPPoE), seria possível filtrar: *"quem estava com este IP CGNAT entre 14h e 18h do dia X?"* — útil quando o mesmo IP rotaciona entre assinantes ao longo do dia.

**Geração de relatório para requisição judicial**
Estruturando a saída com os campos exigidos pela Lei 12.965/2014 (Marco Civil), o script poderia gerar automaticamente o documento de resposta a ofícios policiais ou judiciais, já com os dados do assinante preenchidos.

---

## Stack

- Python 3.x
- `pandas` — agregação e exportação
- `openpyxl` — geração de `.xlsx`
- Sem dependências externas de rede

---

## Confidentiality Notice

> **Os arquivos `sample_input.json` e `sample_output.json` deste repositório contêm exclusivamente dados sintéticos gerados para fins demonstrativos.**

Especificamente:

- Os IPs públicos utilizam o espaço `203.0.113.0/24` reservado pela RFC 5737 para documentação — nunca roteável na internet
- Os IPs CGNAT utilizam o espaço `198.51.100.0/24` (TEST-NET-2), reservado pela RFC 5737 exclusivamente para documentação — nunca roteável, nunca atribuído a nenhum ISP
- Os ranges de porta TCP foram deslocados para uma faixa fictícia (30000–50159) sem correspondência com qualquer ambiente de produção
- O nome de equipamento presente no dataset (`ISP-RTR-VRRP-A-BNG01`) é genérico e não identifica nenhum fabricante, modelo ou operadora real
- **Nenhum CPF, nome, endereço ou qualquer dado pessoal está presente neste repositório**
- A distribuição estatística do dataset (maioria dos ranges com 2–8 ocorrências + um outlier significativo) foi preservada intencionalmente para que o comportamento do algoritmo de correlação seja representativo de um cenário real
- A lógica de correlação do script (`cgnat_audit.py`) permanece inalterada em relação à implementação original

Qualquer semelhança com dados de produção de qualquer operadora é coincidência.

---

