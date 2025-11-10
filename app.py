
import streamlit as st
import pandas as pd
import random
from datetime import datetime, date, time

st.set_page_config(page_title="ContentForge 7.4 • Base", layout="wide")

# ---------- Session boot ----------
if "posts" not in st.session_state:
    st.session_state.posts = []   # generated ideas (not yet scheduled)

if "schedule" not in st.session_state:
    st.session_state.schedule = []  # scheduled items

if "seed" not in st.session_state:
    st.session_state.seed = 42

random.seed(st.session_state.seed)

# ---------- Sidebar: brand profile ----------
st.sidebar.header("Perfil de marca")
brand_name = st.sidebar.text_input("Nome", value=st.session_state.get("brand_name", "Minha Marca"), key="brand_name_input")
niche = st.sidebar.text_input("Nicho/tema", value=st.session_state.get("niche", "moda sustentável"), key="niche_input")
tone = st.sidebar.selectbox("Tom", ["profissional","casual","premium","divertido"], index=0, key="tone_select")
plan = st.sidebar.selectbox("Plano", ["Starter","Pro","Prime"], index=0, key="plan_select")

st.sidebar.markdown("---")
colc1, colc2 = st.sidebar.columns(2)
with colc1:
    credits_text = st.number_input("Créditos texto", min_value=0, value=int(st.session_state.get("credits_text", 100)))
with colc2:
    credits_img = st.number_input("Créditos imagem", min_value=0, value=int(st.session_state.get("credits_img", 10)))
if st.sidebar.button("Reset créditos (simulação)"):
    credits_text = 100
    credits_img = 10
st.sidebar.markdown("---")
# account metrics (for performance estimates)
with st.sidebar.expander("Métricas da conta (estimativas)"):
    followers = st.number_input("Seguidores", min_value=0, value=1500, step=100, key="followers")
    base_eng = st.number_input("Engajamento (%)", min_value=0.0, value=3.5, step=0.1, format="%.1f", key="eng_rate")
    base_reach = st.number_input("Alcance médio por post", min_value=0, value=1500, step=50, key="reach_avg")

st.title("ContentForge v7.4 🍏")
st.caption("Tema base • Sem erros • Pronto a vender")

tabs = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "📤 Export"])

# ---------- Helpers ----------
def make_title(platform, brief, niche, tone):
    base = brief.strip()[:60] if brief else f"Ideias para {niche}"
    verbs = {
        "instagram": ["Mostra", "Apresenta", "Dá a conhecer", "Revela"],
        "tiktok": ["Grava", "Mostra", "Explica", "Desafia"]
    }
    return f"{random.choice(verbs.get(platform, ['Mostra']))} {base}".strip().capitalize()

def score_components(text_len, tone, platform, brief_len):
    # simple, deterministic-ish scoring
    vir = min(10.0, 6.5 + (brief_len/120) + (0.4 if platform=='tiktok' else 0))
    fit = min(10.0, 7.5 + (0.3 if tone in ['premium','profissional'] else 0))
    total = round((vir*0.5 + fit*0.5), 2)
    return round(vir,2), round(fit,2), total

def estimate_engagement(total_score, base_eng):
    # map score 6-9 to +/- percentage
    delta = (total_score - 7.5) * 4.0
    return round(max(0.0, base_eng + delta), 1)

def hashtag_miner(niche, brief):
    base_tags = [w.strip("#").lower() for w in (niche.split()[:3] + (brief.split()[:3] if brief else []))]
    pool = list(set(base_tags + ["tendencias","dicas","howto","looks","novidades","eco","lifestyle","brand"]))
    random.shuffle(pool)
    tags = pool[:8]
    # top 5 recommendation
    rec = tags[:5]
    return [f"#{t}" for t in tags], [f"#{t}" for t in rec]

def ensure_unique_key(prefix, i):
    return f"{prefix}_{i}_{random.randint(1000,9999)}"

# ---------- Tab: Generate ----------
with tabs[0]:
    st.subheader("Geração inteligente")
    platforms = st.multiselect("Plataformas", ["instagram","tiktok"], default=["instagram","tiktok"], key="platforms_select")
    qty = st.slider("Ideias por plataforma", 1, 10, 3, key="ideas_qty")
    brief = st.text_input("O que queres comunicar hoje?", value="", key="brief_input")
    enable_script = st.checkbox("Criar roteiro (Pro+)", value=False)
    manual_hint = st.text_area("⚡ Informação extra (opcional)", placeholder="Contexto, oferta, público-alvo, objecção a rebater, etc.")
    if st.button("⚡ Gerar agora", type="primary"):
        st.session_state.posts = []
        for p in platforms:
            for k in range(qty):
                title = make_title(p, brief or manual_hint or niche, niche, tone)
                ht_all, ht_rec = hashtag_miner(niche, brief or manual_hint or "")
                vir, fit, total = score_components(len(title), tone, p, len(brief or manual_hint or ""))
                rec_badge = False
                post = {
                    "platform": p,
                    "title": title,
                    "copy": f"{brand_name} • {niche} • tom {tone}. {('Objetivo: ' + brief) if brief else ''}".strip(),
                    "hashtags": ht_all,
                    "hashtags_rec": ht_rec,
                    "virality": vir,
                    "brand_fit": fit,
                    "score": total,
                    "eng_est_%": estimate_engagement(total, base_eng),
                }
                st.session_state.posts.append(post)
        # choose recommendation per platform
        for p in platforms:
            cand = [x for x in st.session_state.posts if x["platform"]==p]
            if cand:
                best = max(cand, key=lambda x: x["score"])
                best["recommended"] = True
        st.success("Conteúdo gerado. Revê abaixo e adiciona ao calendário.")
    # Render generated
    for idx, post in enumerate(st.session_state.posts):
        with st.container(border=True):
            header = f"{post['platform'].capitalize()} — {post['title']}"
            if post.get("recommended"):
                header += "  🌟 Nossa recomendação"
            st.markdown(f"**{header}**")
            st.write(post["copy"])
            st.caption("Hashtags: " + " ".join(post["hashtags_rec"]))
            c1,c2,c3 = st.columns(3)
            with c1: st.metric("Virality", post["virality"])
            with c2: st.metric("Brand-fit", post["brand_fit"])
            with c3: st.metric("Score", post["score"])
            # schedule controls
            dkey = ensure_unique_key("date", idx)
            tkey = ensure_unique_key("time", idx)
            day = st.date_input("Dia", value=date.today(), key=dkey)
            hour = st.time_input("Hora", value=time(18,0), key=tkey)
            if st.button("➕ Adicionar ao calendário", key=ensure_unique_key("add", idx)):
                st.session_state.schedule.append({
                    "title": post["title"],
                    "platform": post["platform"],
                    "copy": post["copy"],
                    "hashtags": " ".join(post["hashtags_rec"]),
                    "day": day.isoformat(),
                    "time": hour.strftime("%H:%M"),
                    "virality": post["virality"],
                    "brand_fit": post["brand_fit"],
                    "score": post["score"],
                })
                st.success("Adicionado ao calendário.")

# ---------- Tab: Planner ----------
with tabs[1]:
    st.subheader("Calendário (lista)")
    if not st.session_state.schedule:
        st.info("Sem tarefas ainda. Adiciona a partir da aba **Gerar**.")
    else:
        df = pd.DataFrame(st.session_state.schedule)
        df = df.sort_values(by=["day","time"]).reset_index(drop=True)
        st.dataframe(df, use_container_width=True)
        # remove controls
        for i,row in df.iterrows():
            colA, colB = st.columns([6,1])
            with colA:
                st.caption(f"{row['day']} {row['time']} — {row['platform']} • {row['title']}")
            with colB:
                if st.button("Remover", key=f"rm_{i}_{row['day']}_{row['time']}"):
                    # remove the matching item in original list
                    for j,it in enumerate(st.session_state.schedule):
                        if it["day"]==row["day"] and it["time"]==row["time"] and it["title"]==row["title"]:
                            st.session_state.schedule.pop(j)
                            st.rerun()

# ---------- Tab: Performance ----------
with tabs[2]:
    st.subheader("Performance (estimativas)")
    if not st.session_state.posts:
        st.info("Gera algumas ideias primeiro.")
    else:
        dfp = pd.DataFrame(st.session_state.posts)
        avg_score = round(dfp["score"].mean(),2)
        avg_vir = round(dfp["virality"].mean(),2)
        avg_fit = round(dfp["brand_fit"].mean(),2)
        st.metric("Score médio", avg_score)
        st.metric("Virality média", avg_vir)
        st.metric("Brand-fit médio", avg_fit)
        st.markdown("#### Previsão por post")
        # compute reach & eng
        dfp["alcance_potencial"] = (st.session_state.get("reach_avg",1500) * (dfp["score"]/8.0)).astype(int)
        dfp["+Engajamento (%)"] = [estimate_engagement(s, st.session_state.get("eng_rate",3.5)) for s in dfp["score"]]
        st.dataframe(dfp[["platform","title","score","alcance_potencial","+Engajamento (%)"]], use_container_width=True)

# ---------- Tab: Export ----------
with tabs[3]:
    st.subheader("Exportar")
    posts_df = pd.DataFrame(st.session_state.posts)
    sched_df = pd.DataFrame(st.session_state.schedule)
    colx, coly = st.columns(2)
    with colx:
        st.caption("Posts gerados")
        if not posts_df.empty:
            st.download_button("⬇️ Download posts (CSV)", posts_df.to_csv(index=False).encode("utf-8"), file_name="posts.csv", mime="text/csv")
        else:
            st.info("Sem posts gerados.")
    with coly:
        st.caption("Calendário")
        if not sched_df.empty:
            st.download_button("⬇️ Download calendário (CSV)", sched_df.to_csv(index=False).encode("utf-8"), file_name="calendar.csv", mime="text/csv")
        else:
            st.info("Sem itens no calendário.")
