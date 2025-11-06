from pathlib import Path
import json
import plotly.graph_objects as go

HERE = Path(__file__).parent
JSON_PATH = HERE / "data" / "skilltree.json"

def ensure_json():
    if JSON_PATH.exists():
        return
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    starter = {
      "root": {"id":"start","label":"Start"},
      "paths":[
        {"name":"Breeder","color":"#FFC857","nodes":[
          {"id":"bre_l1_a","label":"Incubação Acelerada","level":1,"desc":"Choca ovos 50% mais rápido."},
          {"id":"bre_l1_b","label":"Herança Seletiva","level":1,"desc":"2 Egg Moves + escolhe Nature."},
          {"id":"bre_l3","label":"Sistema Imunitário","level":3,"desc":"10% para ignorar status (inclui Toxic)."},
          {"id":"bre_l6","label":"Pares Improváveis","level":6,"desc":"Breeding sem grupo compatível."},
          {"id":"bre_l10","label":"Amigos de Infância","level":10,"desc":"+10% no teu Combat Style nos Pokémon breedados."}
        ]},
        {"name":"Especialista de Golpes","color":"#DB3A34","nodes":[
          {"id":"mt_l1_a","label":"Lembranças de Infância","level":1,"desc":"Reaprende moves antigos (só teus)."},
          {"id":"mt_l1_b","label":"Enciclopédia Ambulante","level":1,"desc":"Cada 10 níveis: 1 TM | -50% preço."},
          {"id":"mt_l3_a","label":"Reserva Infinita","level":3,"desc":"Após batalhas (trainer), PP volta ao máximo."},
          {"id":"mt_l3_b","label":"Mestre de Negócios","level":3,"desc":"Funciona com players e NPCs."},
          {"id":"mt_l6","label":"Domínio Universal","level":6,"desc":"Ensina 1 move qualquer (sem signature)."},
          {"id":"mt_l10","label":"Mutação Natural","level":10,"desc":"Muda Nature 2× por sessão."}
        ]},
        {"name":"Colecionador","color":"#177E89","nodes":[
          {"id":"col_l1_a","label":"Tipo Favorito","level":1,"desc":"Escolhe 1 tipo."},
          {"id":"col_l1_b","label":"Afinidade Natural","level":1,"desc":"STAB +3 se for teu tipo."},
          {"id":"col_l1_c","label":"Afinidade de Captura","level":1,"desc":"+15% captura do teu tipo."},
          {"id":"col_l3_a","label":"Aprendizado Acelerado","level":3,"desc":"+40% XP (teu tipo)."},
          {"id":"col_l3_b","label":"Senso Favorito","level":3,"desc":"Detecta raridade do teu tipo na rota."},
          {"id":"col_l6","label":"Segundo Tipo Favorito","level":6,"desc":"Escolhe outro tipo."},
          {"id":"col_l10","label":"Nicho de Conhecimento","level":10,"desc":"Ensina 1 move de dano do mesmo tipo do Pokémon (se for teu tipo)."}
        ]},
        {"name":"Psíquica","color":"#B05CC3","nodes":[
          {"id":"psy_l1_a","label":"Conexão Passada","level":1,"desc":"Visões das últimas 12h."},
          {"id":"psy_l1_b","label":"Visões do Além","level":1,"desc":"2 rerolls/dia (8h ou 2h meditação)."},
          {"id":"psy_l3","label":"Percepção Psíquica","level":3,"desc":"+5% efeitos secundários (sem crítico/flinch)."},
          {"id":"psy_l6","label":"Premonição","level":6,"desc":"1×/batalha: -20% precisão no golpe visto."},
          {"id":"psy_l10","label":"Fortaleza Mental","level":10,"desc":"1×/batalha: anula 1 status/debuff."}
        ]},
        {"name":"Ranger","color":"#118AB2","nodes":[
          {"id":"ran_l1_a","label":"Encanto Radiante","level":1,"desc":"Escolhe 10 números de 1–100 (sorte)."},
          {"id":"ran_l1_b","label":"Fuga Certeira","level":1,"desc":"Fuga garantida."},
          {"id":"ran_l3","label":"Mira Precisa","level":3,"desc":"+5% Accuracy."},
          {"id":"ran_l6","label":"PokeRadar","level":6,"desc":"Rastreia Pokémon já encontrados."},
          {"id":"ran_l10","label":"Amigo da Natureza","level":10,"desc":"Amizade temporária (até cair/1 dia)."}
        ]},
        {"name":"Pesquisador","color":"#06D6A0","nodes":[
          {"id":"res_l1_a","label":"Fusão de Itens","level":1,"desc":"Funde 2 itens compatíveis (consumível)."},
          {"id":"res_l1_b","label":"Prodígio","level":1,"desc":"Moves 2 níveis antes."},
          {"id":"res_l3","label":"PC Portátil","level":3,"desc":"Acessa o PC em qualquer lugar."},
          {"id":"res_l6","label":"Anticipation","level":6,"desc":"Avisa SE/Self-Destruct/Explosion ao entrar."},
          {"id":"res_l10","label":"Troca de Talento","level":10,"desc":"Switch p/ Ability oculta (ou outra normal)."}
        ]}
      ]
    }
    JSON_PATH.write_text(json.dumps(starter, ensure_ascii=False, indent=2), encoding="utf-8")

def render_tree_html() -> str:
    ensure_json()
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    root = data["root"]; paths = data["paths"]

    # layout: columns centered at x=0; root on top
    x_spacing, y_step = 2.5, 1.6
    num_cols = len(paths)
    x0 = -(num_cols - 1) * x_spacing / 2.0
    col_x = [x0 + i*x_spacing for i in range(num_cols)]

    pos = {root["id"]: (0.0, 0.0)}

    for i, p in enumerate(paths):
        x = col_x[i]
        for j, n in enumerate(p["nodes"], start=1):
            pos[n["id"]] = (x, -j*y_step)

    # build fig
    edge_x, edge_y = [], []
    for p in paths:
        nodes = p["nodes"]
        if not nodes: continue
        # root -> first
        a, b = root["id"], nodes[0]["id"]
        x0,y0 = pos[a]; x1,y1 = pos[b]
        edge_x += [x0,x1,None]; edge_y += [y0,y1,None]
        # chain
        for i in range(len(nodes)-1):
            a, b = nodes[i]["id"], nodes[i+1]["id"]
            x0,y0 = pos[a]; x1,y1 = pos[b]
            edge_x += [x0,x1,None]; edge_y += [y0,y1,None]

    edge_trace = go.Scatter(x=edge_x, y=edge_y, mode="lines",
                            line=dict(width=2,color="#5b6472"),
                            hoverinfo="skip", name="Links")

    traces = [edge_trace]

    # root
    traces.append(go.Scatter(
        x=[0], y=[0], mode="markers+text", text=[root.get("label","Start")],
        textposition="top center",
        marker=dict(size=22, color="#FFFFFF", line=dict(width=2, color="#111")),
        name="Start", hovertemplate="<b>Start</b><extra></extra>"
    ))

    for p in paths:
        xs, ys, labels, hovers = [], [], [], []
        for n in p["nodes"]:
            x,y = pos[n["id"]]
            xs.append(x); ys.append(y); labels.append(n["label"])
            hovers.append(
                f"<b>{n['label']}</b><br>Path: {p['name']} · Nível: {n.get('level','?')}<br><i>{n.get('desc','')}</i>"
            )
        traces.append(go.Scatter(
            x=xs, y=ys, mode="markers+text", text=labels, textposition="bottom center",
            marker=dict(size=18, color=p.get("color","#999"), line=dict(width=1, color="#222")),
            hovertemplate="%{hovertext}<extra></extra>", hovertext=hovers, name=p["name"]
        ))

    fig = go.Figure(traces)
    fig.update_layout(
        showlegend=True, hovermode="closest",
        plot_bgcolor="#0e1117", paper_bgcolor="#0e1117",
        font=dict(color="#f2f2f2"),
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        margin=dict(l=10,r=10,t=10,b=10), height=800
    )
    # return a full HTML <div> for embedding
    return fig.to_html(include_plotlyjs="cdn", full_html=False)