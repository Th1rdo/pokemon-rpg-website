#!/usr/bin/env python3
import json
from pathlib import Path
import networkx as nx
import plotly.graph_objects as go

JSON_PATH = Path("../../others/skilltree.json")

# --------- create a starter JSON if missing (you can edit later) ----------
if not JSON_PATH.exists():
    starter = {
        "root": {"id": "start", "label": "Start"},
        "paths": [
            {
                "name": "Breeder",
                "color": "#FFC857",
                "nodes": [
                    {"id":"bre_l1_a","label":"Incubação Acelerada","level":1,
                     "desc":"Choca ovos 50% mais rápido."},
                    {"id":"bre_l1_b","label":"Herança Seletiva","level":1,
                     "desc":"Escolhe 2 Egg Moves e a Nature do Pokémon."},
                    {"id":"bre_l3","label":"Sistema Imunitário","level":3,
                     "desc":"Seus Pokémon têm 10% de chance de ignorar status (inclui Toxic)."},
                    {"id":"bre_l6","label":"Pares Improváveis","level":6,
                     "desc":"Pode cruzar Pokémon sem grupo de ovo compatível."},
                    {"id":"bre_l10","label":"Amigos de Infância","level":10,
                     "desc":"Pokémon breedados ganham +10% no teu Combat Style."}
                ]
            },
            {
                "name": "Especialista de Golpes",
                "color": "#DB3A34",
                "nodes": [
                    {"id":"mt_l1_a","label":"Lembranças de Infância","level":1,
                     "desc":"Reaprende moves antigos (só seus Pokémon)."},
                    {"id":"mt_l1_b","label":"Enciclopédia Ambulante","level":1,
                     "desc":"A cada 10 níveis, ensina 1 move de TM; 50% off em TMs."},
                    {"id":"mt_l3_a","label":"Reserva Infinita","level":3,
                     "desc":"Após batalhas contra trainers, PP dos seus Pokémon volta ao máximo."},
                    {"id":"mt_l3_b","label":"Mestre de Negócios","level":3,
                     "desc":"Habilidades funcionam com outros players e NPCs."},
                    {"id":"mt_l6","label":"Domínio Universal","level":6,
                     "desc":"Ensina 1 move qualquer (exceto signature moves)."},
                    {"id":"mt_l10","label":"Mutação Natural","level":10,
                     "desc":"Muda a Nature de um Pokémon (2× por sessão)."}
                ]
            },
            {
                "name": "Colecionador",
                "color": "#177E89",
                "nodes": [
                    {"id":"col_l1_a","label":"Tipo Favorito","level":1,
                     "desc":"Escolhe 1 tipo favorito."},
                    {"id":"col_l1_b","label":"Afinidade Natural","level":1,
                     "desc":"Se o Pokémon e o golpe forem do teu tipo favorito: STAB +3 (em vez de +2)."},
                    {"id":"col_l1_c","label":"Afinidade de Captura","level":1,
                     "desc":"Captura de Pokémon do teu tipo favorito +15%."},
                    {"id":"col_l3_a","label":"Aprendizado Acelerado","level":3,
                     "desc":"Pokémon do teu tipo favorito ganham +40% XP."},
                    {"id":"col_l3_b","label":"Senso Favorito","level":3,
                     "desc":"Detecta presença e raridade do teu tipo favorito na rota (não revela quais)."},
                    {"id":"col_l6","label":"Segundo Tipo Favorito","level":6,
                     "desc":"Escolhe outro tipo favorito."},
                    {"id":"col_l10","label":"Nicho de Conhecimento","level":10,
                     "desc":"Ensina 1 move de dano do mesmo tipo do Pokémon (se for do teu tipo favorito)."}
                ]
            },
            {
                "name": "Psíquica",
                "color": "#B05CC3",
                "nodes": [
                    {"id":"psy_l1_a","label":"Conexão Passada","level":1,
                     "desc":"Vê visões do que ocorreu com um objeto/Pokémon nas últimas 12h."},
                    {"id":"psy_l1_b","label":"Visões do Além","level":1,
                     "desc":"2 cargas/dia para rerrolar falhas; recupera em 8h ou meditando 2h."},
                    {"id":"psy_l3","label":"Percepção Psíquica","level":3,
                     "desc":"+5% de chance para efeitos secundários (não afeta crítico/flinch)."},
                    {"id":"psy_l6","label":"Premonição","level":6,
                     "desc":"1×/batalha: após ver o ataque do oponente, -20% de precisão nesse golpe."},
                    {"id":"psy_l10","label":"Fortaleza Mental","level":10,
                     "desc":"1×/batalha: anula qualquer status ou debuff em você ou seu Pokémon."}
                ]
            },
            {
                "name": "Ranger",
                "color": "#118AB2",
                "nodes": [
                    {"id":"ran_l1_a","label":"Encanto Radiante","level":1,
                     "desc":"Escolhe 10 números (1–100); em encontros, d100 igual vira evento especial/sorte."},
                    {"id":"ran_l1_b","label":"Fuga Certeira","level":1,
                     "desc":"Fuga garantida de encontros."},
                    {"id":"ran_l3","label":"Mira Precisa","level":3,
                     "desc":"+5% Accuracy em todos os moves."},
                    {"id":"ran_l6","label":"PokeRadar","level":6,
                     "desc":"Rastreia Pokémon já encontrados em uma área."},
                    {"id":"ran_l10","label":"Amigo da Natureza","level":10,
                     "desc":"Faz amizade temporária com um selvagem (até cair ou 1 dia)."}
                ]
            },
            {
                "name": "Pesquisador",
                "color": "#06D6A0",
                "nodes": [
                    {"id":"res_l1_a","label":"Fusão de Itens","level":1,
                     "desc":"Funde dois itens tematicamente compatíveis (consumível único)."},
                    {"id":"res_l1_b","label":"Prodígio","level":1,
                     "desc":"Moves aprendidos 2 níveis antes do normal."},
                    {"id":"res_l3","label":"PC Portátil","level":3,
                     "desc":"Acessa o PC em qualquer lugar."},
                    {"id":"res_l6","label":"Anticipation","level":6,
                     "desc":"Ao entrar um Pokémon: o mestre avisa se há SE, Self-Destruct ou Explosion."},
                    {"id":"res_l10","label":"Troca de Talento","level":10,
                     "desc":"Troca para Ability oculta (se houver) ou para outra normal."}
                ]
            }
        ]
    }
    JSON_PATH.write_text(json.dumps(starter, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ℹ️  Created starter skilltree.json — edit it then re-run.")

# ----------------- load data -----------------
data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
root = data["root"]
paths = data["paths"]

# ----------------- build graph ----------------
G = nx.DiGraph()
G.add_node(root["id"], **root, path="ROOT", color="#EDEDED")

# add nodes/edges per path (linear chains)
for p in paths:
    nodes = p["nodes"]
    # chain edges inside the path
    for i in range(len(nodes)-1):
        G.add_edge(nodes[i]["id"], nodes[i+1]["id"], path=p["name"])
    # connect root -> first node of each path
    if nodes:
        G.add_edge(root["id"], nodes[0]["id"], path=p["name"])
    # add node attributes
    for n in nodes:
        G.add_node(n["id"],
                   label=n["label"],
                   level=n.get("level","?"),
                   desc=n.get("desc",""),
                   path=p["name"],
                   color=p.get("color","#AAAAAA"))

# ----------------- compute vertical layout ----------------
# columns centered around x=0
x_spacing = 2.5
y_step = 1.6

num_cols = len(paths)
x0 = - (num_cols - 1) * x_spacing / 2.0  # center columns
col_x = [x0 + i*x_spacing for i in range(num_cols)]

pos = {}
# root at top center
pos[root["id"]] = (0.0, 0.0)

for i, p in enumerate(paths):
    x = col_x[i]
    # place its chain downward
    for j, n in enumerate(p["nodes"], start=1):
        pos[n["id"]] = (x, -j * y_step)

# ----------------- traces ----------------
# edges
edge_x, edge_y = [], []
for a,b in G.edges():
    x0,y0 = pos[a]; x1,y1 = pos[b]
    edge_x += [x0,x1,None]; edge_y += [y0,y1,None]

edge_trace = go.Scatter(
    x=edge_x, y=edge_y, mode="lines",
    line=dict(width=2, color="#5b6472"), hoverinfo="skip", name="Links"
)

# nodes grouped by path (for legend + colors)
traces = [edge_trace]

# root
root_trace = go.Scatter(
    x=[pos[root["id"]][0]], y=[pos[root["id"]][1]],
    mode="markers+text",
    text=[root.get("label","Start")],
    textposition="top center",
    marker=dict(size=22, color="#FFFFFF", line=dict(width=2, color="#111")),
    name="Start",
    hovertemplate="<b>Start</b><extra></extra>"
)
traces.append(root_trace)

for p in paths:
    xs, ys, labels, hovers = [], [], [], []
    for n in p["nodes"]:
        x,y = pos[n["id"]]
        xs.append(x); ys.append(y)
        labels.append(n["label"])
        hovers.append(
            f"<b>{n['label']}</b><br>"
            f"Path: {p['name']} · Nível: {n.get('level','?')}<br>"
            f"<i>{n.get('desc','')}</i>"
        )
    traces.append(
        go.Scatter(
            x=xs, y=ys,
            mode="markers+text",
            text=labels,
            textposition="bottom center",
            marker=dict(size=18, color=p.get("color","#999"), line=dict(width=1, color="#222")),
            hovertemplate="%{hovertext}<extra></extra>",
            hovertext=hovers,
            name=p["name"]
        )
    )

fig = go.Figure(traces)
fig.update_layout(
    title="Pokémon RPG Skill Tree (Vertical, JSON-driven)",
    showlegend=True, hovermode="closest",
    plot_bgcolor="#0e1117", paper_bgcolor="#0e1117",
    font=dict(color="#f2f2f2"),
    xaxis=dict(visible=False), yaxis=dict(visible=False),
    margin=dict(l=20, r=20, t=50, b=20)
)
fig.write_html("skilltree_vertical.html", include_plotlyjs="cdn")
print("✅ Wrote skilltree_vertical.html")